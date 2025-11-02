"""
Water Meter Serial Number Reader
Reads serial numbers from the golden ring on water meters using OCR.
"""

import os
import math
import numpy as np
import cv2
import argparse
from tqdm import tqdm

# CRAFT imports
from craft_text_detector import load_craftnet_model, load_refinenet_model, empty_cuda_cache
from craft_predict_batch import get_prediction_batch

# Pre-processing imports
from image_processing import images_to_rects
from craft_text_detector.file_utils import rectify_poly


def moving_average_filter(arr, n=3):
    """Smooth 1D signal arr with moving average filter of size n"""
    ret = np.cumsum(arr, dtype=float)
    ret[n:] = ret[n:] - ret[:-n]
    return ret[n - 1:] / n


def adjust_rect(rect):
    """Adjust warped ring image so that text isn't cut off"""
    blurred = cv2.medianBlur(cv2.cvtColor(rect, cv2.COLOR_BGR2GRAY), 13)
    thresholded = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 51, 10)
    smoothed = moving_average_filter(thresholded.sum(axis=0), n=113)
    optimum_shift = smoothed.argmax()
    return np.roll(rect, axis=1, shift=-optimum_shift)


def extract_text_crops(images, prediction_result, save_dir=None):
    """
    Extract text crops from CRAFT bounding boxes
    
    Args:
        images: list of rectangular warped images
        prediction_result: CRAFT output dictionary with 'boxess' key
        save_dir: optional directory to save crops for visualization
    
    Returns:
        list: list of crops for each image
    """
    all_crops = []
    
    if save_dir:
        os.makedirs(save_dir, exist_ok=True)
    
    for i, boxes in enumerate(prediction_result["boxess"]):
        image_crops = []
        for j, region in enumerate(boxes):
            crop = rectify_poly(images[i], region)
            image_crops.append(crop)
            
            if save_dir:
                cv2.imwrite(os.path.join(save_dir, f"crop_{i}_{j}.png"), crop)
                # Also save flipped version for orientation detection
                flipped = np.flip(crop, axis=(0, 1))
                cv2.imwrite(os.path.join(save_dir, f"crop_{i}_{j}_flipped.png"), flipped)
        
        all_crops.append(image_crops)
    
    return all_crops


def read_water_meter_serial(image_path, 
                           text_threshold=0.7,
                           link_threshold=0.7,
                           low_text=0.4,
                           inner_radius_factor=0.5,
                           outer_radius_factor=0.5,
                           cuda=False,
                           verbose=False,
                           save_intermediate=None):
    """
    Read serial number from water meter golden ring image
    
    Args:
        image_path: path to water meter image
        text_threshold: CRAFT text detection threshold
        link_threshold: CRAFT link detection threshold
        low_text: CRAFT low text threshold
        inner_radius_factor: inner ring radius ratio (0-1)
        outer_radius_factor: outer ring radius ratio (0-1)
        cuda: whether to use CUDA for inference
        verbose: print intermediate results
        save_intermediate: directory to save intermediate images (None to skip)
    
    Returns:
        dict: results with 'crops' (list of detected text regions) and metadata
    """
    if verbose:
        print(f"Processing image: {image_path}")
    
    # Load image
    ring_image = cv2.imread(image_path)
    if ring_image is None:
        raise ValueError(f"Could not load image from {image_path}")
    
    # Step 1: Warp from polar coordinates to rectangle
    size = ring_image.shape[0]
    outer_radius = int(size * outer_radius_factor)
    
    warped = cv2.warpPolar(ring_image, (size, int(size * math.pi)), 
                          (outer_radius, outer_radius), outer_radius, 0)
    straightened = cv2.rotate(warped, cv2.ROTATE_90_COUNTERCLOCKWISE)
    cropped = straightened[:int(straightened.shape[0] * (1 - inner_radius_factor)), :]
    
    image = cv2.cvtColor(cropped, cv2.COLOR_BGR2RGB)
    adjusted_image = adjust_rect(image)
    
    if verbose:
        print(f"Warped image shape: {adjusted_image.shape}")
    
    # Step 2: Load CRAFT models
    refine_net = load_refinenet_model(cuda=cuda)
    craft_net = load_craftnet_model(cuda=cuda)
    
    if verbose:
        print("Loaded CRAFT models")
    
    # Step 3: Detect text regions
    prediction_result = get_prediction_batch(
        images=[adjusted_image],
        craft_net=craft_net,
        refine_net=refine_net,
        text_threshold=text_threshold,
        link_threshold=link_threshold,
        low_text=low_text,
        cuda=cuda,
        long_size=1280
    )
    
    if cuda:
        empty_cuda_cache()
    
    num_boxes = len(prediction_result["boxess"][0])
    
    if verbose:
        print(f"Detected {num_boxes} text regions")
        print(f"Inference time: {prediction_result['times']}")
    
    # Step 4: Extract text crops
    crops = extract_text_crops([adjusted_image], prediction_result, 
                               save_dir=save_intermediate)
    
    results = {
        'image_path': image_path,
        'warped_image': adjusted_image,
        'num_regions': num_boxes,
        'crops': crops[0] if crops else [],
        'bounding_boxes': prediction_result["boxess"][0],
        'times': prediction_result['times']
    }
    
    return results


def process_batch(image_paths, output_dir="output", **kwargs):
    """
    Process a batch of images
    
    Args:
        image_paths: list of image paths
        output_dir: directory to save results
        **kwargs: additional arguments passed to read_water_meter_serial
    """
    os.makedirs(output_dir, exist_ok=True)
    
    all_results = []
    for image_path in tqdm(image_paths, desc="Processing images"):
        save_intermediate = os.path.join(output_dir, 
                                       os.path.splitext(os.path.basename(image_path))[0])
        
        try:
            result = read_water_meter_serial(
                image_path,
                save_intermediate=save_intermediate,
                **kwargs
            )
            all_results.append(result)
        except Exception as e:
            print(f"Error processing {image_path}: {e}")
            all_results.append({
                'image_path': image_path,
                'error': str(e)
            })
    
    return all_results


def main():
    parser = argparse.ArgumentParser(
        description="Read serial numbers from water meter golden rings"
    )
    parser.add_argument(
        'input',
        help='Input image file or directory containing images'
    )
    parser.add_argument(
        '-o', '--output',
        default='output',
        help='Output directory for results'
    )
    parser.add_argument(
        '--text-threshold',
        type=float,
        default=0.7,
        help='CRAFT text threshold (default: 0.7)'
    )
    parser.add_argument(
        '--link-threshold',
        type=float,
        default=0.7,
        help='CRAFT link threshold (default: 0.7)'
    )
    parser.add_argument(
        '--low-text',
        type=float,
        default=0.4,
        help='CRAFT low text threshold (default: 0.4)'
    )
    parser.add_argument(
        '--inner-radius',
        type=float,
        default=0.5,
        help='Inner ring radius factor (default: 0.5)'
    )
    parser.add_argument(
        '--outer-radius',
        type=float,
        default=0.5,
        help='Outer ring radius factor (default: 0.5)'
    )
    parser.add_argument(
        '--cuda',
        action='store_true',
        help='Use CUDA for inference'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Print detailed information'
    )
    
    args = parser.parse_args()
    
    # Collect input images
    if os.path.isfile(args.input):
        image_paths = [args.input]
    elif os.path.isdir(args.input):
        image_paths = [
            os.path.join(args.input, f) 
            for f in os.listdir(args.input)
            if f.lower().endswith(('.png', '.jpg', '.jpeg'))
        ]
    else:
        raise ValueError(f"Input '{args.input}' is not a valid file or directory")
    
    if not image_paths:
        raise ValueError(f"No images found in '{args.input}'")
    
    print(f"Found {len(image_paths)} image(s) to process")
    
    # Process images
    results = process_batch(
        image_paths,
        output_dir=args.output,
        text_threshold=args.text_threshold,
        link_threshold=args.link_threshold,
        low_text=args.low_text,
        inner_radius_factor=args.inner_radius,
        outer_radius_factor=args.outer_radius,
        cuda=args.cuda,
        verbose=args.verbose
    )
    
    # Print summary
    print("\n" + "="*80)
    print("RESULTS SUMMARY")
    print("="*80)
    
    for i, result in enumerate(results):
        print(f"\n{i+1}. {result['image_path']}")
        if 'error' in result:
            print(f"   ERROR: {result['error']}")
        else:
            print(f"   Detected {result['num_regions']} text region(s)")
            print(f"   Total inference time: {sum(result['times'].values()):.2f}s")
    
    print("\n" + "="*80)
    print(f"Results saved to: {args.output}")
    print("="*80 + "\n")
    
    print("\nNext steps:")
    print("1. Review the extracted text crops in the output directory")
    print("2. Run OCR on the crops using the Deep Text Recognition Benchmark:")
    print(f"   python deep-text-recognition-benchmark/demo_func.py \\")
    print(f"       --Transformation None --FeatureExtraction ResNet \\")
    print(f"       --SequenceModeling None --Prediction CTC \\")
    print(f"       --image_folder {args.output}/*/crop_*.png \\")
    print(f"       --saved_model deep-text-recognition-benchmark/None-ResNet-None-CTC.pth")


if __name__ == '__main__':
    main()

