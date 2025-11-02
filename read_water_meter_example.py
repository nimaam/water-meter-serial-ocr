"""
Simple example script for reading water meter serial numbers
"""

import os
from read_water_meter_serial import read_water_meter_serial
import matplotlib.pyplot as plt


def main():
    # Example usage
    print("Water Meter Serial Number Reader - Example")
    print("=" * 60)
    
    # Replace with your image path
    image_path = "data/test_images/your_image.jpg"  # Update this path
    
    if not os.path.exists(image_path):
        print(f"\nError: Image not found at {image_path}")
        print("Please update the 'image_path' variable with your water meter image.")
        print("\nTo use this script:")
        print("1. Place your water meter images in a folder (e.g., 'data/test_images')")
        print("2. Update the 'image_path' variable above")
        print("3. Run: python read_water_meter_example.py")
        return
    
    try:
        # Read the serial number
        print(f"Processing image: {image_path}\n")
        
        result = read_water_meter_serial(
            image_path,
            text_threshold=0.7,  # Adjust if too many/few text regions detected
            link_threshold=0.7,
            low_text=0.4,
            inner_radius_factor=0.5,  # Adjust based on your meter's ring position
            outer_radius_factor=0.5,
            cuda=False,  # Set to True if you have GPU
            verbose=True,
            save_intermediate="output/demo"  # Saves intermediate results here
        )
        
        print("\n" + "=" * 60)
        print("RESULTS")
        print("=" * 60)
        print(f"Detected {result['num_regions']} text region(s)")
        print(f"\nInference breakdown:")
        for stage, time in result['times'].items():
            print(f"  {stage}: {time:.2f}s")
        
        print(f"\nIntermediate results saved to: output/demo/")
        print("\nReview the detected text crops in output/demo/")
        print("Each crop shows a detected text region on the golden ring.")
        
        # Visualize the warped image
        if 'warped_image' in result:
            plt.figure(figsize=(15, 3))
            plt.imshow(result['warped_image'])
            plt.title("Warped Golden Ring (rectangular view)")
            plt.axis('off')
            plt.tight_layout()
            plt.savefig("output/demo/warped_ring.png", dpi=150, bbox_inches='tight')
            print("\nWarped ring saved to: output/demo/warped_ring.png")
        
        print("\n" + "=" * 60)
        print("NEXT STEP: Run OCR on the text crops")
        print("=" * 60)
        print("\nTo extract the actual text from the crops, run:")
        print("\npython deep-text-recognition-benchmark/demo_func.py \\")
        print("    --Transformation None --FeatureExtraction ResNet \\")
        print("    --SequenceModeling None --Prediction CTC \\")
        print("    --image_folder output/demo \\")
        print("    --saved_model deep-text-recognition-benchmark/None-ResNet-None-CTC.pth \\")
        print("    --sensitive  # Include capital letters")
        print("\nThis will read all crop images and output text predictions with confidence scores.")
        
    except Exception as e:
        print(f"\nError processing image: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

