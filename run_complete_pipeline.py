"""
Complete automated pipeline for reading water meter serial numbers
Combines text detection and OCR into one workflow
"""

import os
import sys
import subprocess
import glob
from pathlib import Path


def run_command(cmd, description):
    """Run a shell command and handle errors"""
    print(f"\n{'='*80}")
    print(f"STEP: {description}")
    print(f"{'='*80}")
    print(f"Running: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"ERROR: {e}")
        if e.stderr:
            print(e.stderr)
        return False
    except FileNotFoundError:
        print(f"ERROR: Command not found. Make sure all dependencies are installed.")
        return False


def read_results(log_file):
    """Parse OCR results from log file"""
    results = {}
    if not os.path.exists(log_file):
        return results
    
    with open(log_file, 'r') as f:
        for line in f:
            line = line.strip()
            if ',' in line:
                parts = line.split(',')
                if len(parts) >= 3:
                    img_name, text, confidence = parts[0], parts[1], parts[2]
                    # Extract crop number from filename
                    crop_num = img_name.split('_')[1] if '_' in img_name else 'unknown'
                    if crop_num not in results or float(confidence) > float(results[crop_num][1]):
                        results[crop_num] = (text, confidence)
    return results


def main():
    print("="*80)
    print("WATER METER SERIAL NUMBER READER - Complete Pipeline")
    print("="*80)
    
    # Parse arguments
    if len(sys.argv) < 2:
        print("\nUsage:")
        print("  python run_complete_pipeline.py <input_path> [output_dir]")
        print("\nExamples:")
        print("  python run_complete_pipeline.py data/test_images/")
        print("  python run_complete_pipeline.py image.jpg output/")
        print("  python run_complete_pipeline.py /path/to/images/ results/")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "output"
    
    # Validate input
    if not os.path.exists(input_path):
        print(f"\nERROR: Input path '{input_path}' does not exist")
        sys.exit(1)
    
    # Check if directory or single file
    if os.path.isfile(input_path):
        image_paths = [input_path]
        print(f"\nProcessing single image: {input_path}")
    else:
        # Find all images in directory
        image_paths = []
        for ext in ['*.jpg', '*.jpeg', '*.png', '*.JPG', '*.JPEG', '*.PNG']:
            image_paths.extend(glob.glob(os.path.join(input_path, ext)))
        
        if not image_paths:
            print(f"\nERROR: No images found in '{input_path}'")
            sys.exit(1)
        
        print(f"\nFound {len(image_paths)} image(s) to process")
    
    # Step 1: Text Detection
    detect_cmd = [
        sys.executable, 'read_water_meter_serial.py',
        input_path,
        '-o', output_dir,
        '--verbose'
    ]
    
    if not run_command(detect_cmd, "Text Detection with CRAFT"):
        print("\nText detection failed. Please check your input images and configuration.")
        sys.exit(1)
    
    # Step 2: Run OCR on detected crops
    print("\n" + "="*80)
    print("STEP: Text Recognition with OCR")
    print("="*80)
    
    # Find all crop directories
    crop_dirs = [d for d in glob.glob(os.path.join(output_dir, '*')) 
                if os.path.isdir(d) and 'crop' not in d]
    
    if not crop_dirs:
        print("No crop directories found. Text detection may not have found any text regions.")
        print("Try adjusting thresholds or checking your images.")
        sys.exit(1)
    
    # Check if OCR model exists
    ocr_model = "deep-text-recognition-benchmark/None-ResNet-None-CTC.pth"
    if not os.path.exists(ocr_model):
        print(f"\nERROR: OCR model not found at '{ocr_model}'")
        print("Please download None-ResNet-None-CTC.pth from:")
        print("https://github.com/clovaai/deep-text-recognition-benchmark")
        sys.exit(1)
    
    # Process each image's crops
    all_results = {}
    for crop_dir in crop_dirs:
        # Get all crop images in this directory
        crop_images = glob.glob(os.path.join(crop_dir, "crop_*.png"))
        if not crop_images:
            continue
        
        image_name = os.path.basename(crop_dir)
        print(f"\nProcessing crops from: {image_name}")
        
        ocr_cmd = [
            sys.executable, 
            'deep-text-recognition-benchmark/demo_func.py',
            '--Transformation', 'None',
            '--FeatureExtraction', 'ResNet',
            '--SequenceModeling', 'None',
            '--Prediction', 'CTC',
            '--image_folder', crop_dir,
            '--saved_model', ocr_model,
            '--sensitive',
            '--workers', '4',
            '--batch_size', '192'
        ]
        
        if run_command(ocr_cmd, f"OCR for {image_name}"):
            # Read results
            log_file = "log_demo_result.txt"
            if os.path.exists(log_file):
                results = read_results(log_file)
                all_results[image_name] = results
                
                # Clean up log file for next iteration
                if len(crop_dirs) > 1:
                    os.remove(log_file)
        else:
            print(f"OCR failed for {image_name}, skipping...")
    
    # Step 3: Display Summary
    print("\n" + "="*80)
    print("RESULTS SUMMARY")
    print("="*80)
    
    if not all_results:
        print("\nNo results found. Please check:")
        print("1. Text crops were detected correctly")
        print("2. OCR model is working")
        print("3. Image quality is sufficient")
    else:
        for image_name, results in all_results.items():
            print(f"\n{image_name}:")
            if not results:
                print("  No text regions detected")
            else:
                # Sort by confidence
                sorted_results = sorted(results.items(), 
                                      key=lambda x: float(x[1][1]), 
                                      reverse=True)
                for crop_num, (text, conf) in sorted_results:
                    print(f"  Crop {crop_num}: '{text}' (confidence: {conf})")
                
                # Suggest most likely serial number
                if len(sorted_results) > 0:
                    best_text, best_conf = sorted_results[0][1]
                    print(f"\n  Suggested Serial: '{best_text}' (confidence: {best_conf})")
    
    print("\n" + "="*80)
    print("Processing complete!")
    print("="*80)
    print(f"\nOutput saved to: {output_dir}")
    print("\nNext steps:")
    print("1. Review the text crops in the output directory")
    print("2. Manually verify the suggested serial numbers")
    print("3. Adjust thresholds if needed and re-run")


if __name__ == '__main__':
    main()

