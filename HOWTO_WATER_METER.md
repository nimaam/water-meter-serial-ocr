# How to Read Serial Numbers from Water Meter Golden Rings

This guide will walk you through the complete process of extracting serial numbers from water meter golden rings using this OCR system.

## Overview

The system uses a 4-stage pipeline to read text from curved surfaces:
1. **Image Preprocessing**: Warp the circular golden ring to a flat rectangle
2. **Text Detection**: Use CRAFT to find all text regions
3. **Text Recognition**: Use Deep Text Recognition Benchmark to read the text
4. **Post-processing**: Handle orientation and combine results

## Step-by-Step Instructions

### Prerequisites Installation

```bash
# Install CRAFT text detector
pip install craft-text-detector

# Install other dependencies
pip install fuzzywuzzy python-Levenshtein opencv-python matplotlib numpy tqdm

# Download the OCR model
# Get None-ResNet-None-CTC.pth from:
# https://github.com/clovaai/deep-text-recognition-benchmark#run-demo-with-pretrained-model
# Save it to: deep-text-recognition-benchmark/None-ResNet-None-CTC.pth
```

### Step 1: Prepare Your Images

Create a folder for your water meter images:
```bash
mkdir -p data/test_images
```

Place your water meter images in this folder. Images should:
- Be square and centered on the golden ring
- Have the golden ring clearly visible
- Ideally have high resolution for better results

### Step 2: Detect Text Regions

Run the detection script:
```bash
python read_water_meter_serial.py data/test_images/ -o output --verbose
```

**What this does:**
- Loads all images from `data/test_images/`
- Warps each circular golden ring to a rectangular image
- Detects all text regions using CRAFT
- Saves individual text crops to `output/[image_name]/`

**Troubleshooting:**

If text regions are not detected correctly, adjust the thresholds:

```bash
# More conservative detection (fewer false positives)
python read_water_meter_serial.py data/test_images/ -o output \
    --text-threshold 0.8 \
    --link-threshold 0.8 \
    --low-text 0.5

# More aggressive detection (catch more text, may have false positives)
python read_water_meter_serial.py data/test_images/ -o output \
    --text-threshold 0.5 \
    --link-threshold 0.5 \
    --low-text 0.3
```

If the text is cut off in the warped image:
```bash
# Adjust ring boundaries (try values between 0.3 and 0.7)
python read_water_meter_serial.py data/test_images/ -o output \
    --inner-radius 0.4 \
    --outer-radius 0.6
```

### Step 3: Review Detected Text Crops

Check the output directory:
```bash
ls output/
```

For each image, you'll find:
- `warped_ring.png` - The golden ring unwrapped to a rectangle
- `crop_0_0.png`, `crop_0_1.png`, etc. - Individual text regions detected

Review these crops to verify the detection is working correctly.

### Step 4: Run OCR on Detected Text

Now extract the actual text from the crops:

```bash
# For all crops from all images
python deep-text-recognition-benchmark/demo_func.py \
    --Transformation None --FeatureExtraction ResNet \
    --SequenceModeling None --Prediction CTC \
    --image_folder output/[your_image_name]/ \
    --saved_model deep-text-recognition-benchmark/None-ResNet-None-CTC.pth \
    --sensitive \
    --workers 4 \
    --batch_size 192
```

**Alternative: Process all crops at once**

If you want to process all crops from all images simultaneously:

```bash
# Create a folder with all crops
mkdir -p output/all_crops
find output/ -name "crop_*.png" -exec cp {} output/all_crops/ \;

# Run OCR
python deep-text-recognition-benchmark/demo_func.py \
    --Transformation None --FeatureExtraction ResNet \
    --SequenceModeling None --Prediction CTC \
    --image_folder output/all_crops/ \
    --saved_model deep-text-recognition-benchmark/None-ResNet-None-CTC.pth \
    --sensitive
```

### Step 5: View Results

Check the OCR results:
```bash
cat log_demo_result.txt
```

The output format is:
```
image_path, predicted_text, confidence_score
```

Example output:
```
crop_0_0.png,ISKI,0.8567
crop_0_0_flipped.png,ISKI,0.2341
crop_0_1.png,200655631,0.9123
crop_0_1_flipped.png,200655631,0.1892
```

**Reading the results:**
- Each crop has two entries: original and flipped (for orientation detection)
- Higher confidence scores indicate better recognition
- Compare original vs flipped scores to determine correct orientation
- Serial numbers typically have high confidence (>0.8)

### Step 6: Combine Results

Currently, you need to manually review the results and identify the serial number. Based on the examples:
- The serial number is usually alphanumeric (e.g., "ISKI 200655631", "9781999", "7965276")
- It appears once or twice on the golden ring
- Ignore other text like brand names, model numbers, etc.

## Complete Workflow Example

Here's a complete example from start to finish:

```bash
# 1. Setup (one time only)
pip install craft-text-detector fuzzywuzzy python-Levenshtein opencv-python matplotlib numpy
# Download None-ResNet-None-CTC.pth to deep-text-recognition-benchmark/

# 2. Prepare images
mkdir -p data/test_images
# Copy your water meter images to data/test_images/

# 3. Detect text regions
python read_water_meter_serial.py data/test_images/ -o output --verbose

# 4. For each image, run OCR
python deep-text-recognition-benchmark/demo_func.py \
    --Transformation None --FeatureExtraction ResNet \
    --SequenceModeling None --Prediction CTC \
    --image_folder output/test_image_1/ \
    --saved_model deep-text-recognition-benchmark/None-ResNet-None-CTC.pth \
    --sensitive

# 5. View results
cat log_demo_result.txt | grep -v flipped  # Ignore flipped versions
```

## Using GPU for Faster Processing

If you have a CUDA-compatible GPU:

```bash
# Install PyTorch with CUDA support
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# Run with GPU acceleration
python read_water_meter_serial.py data/test_images/ -o output --cuda

python deep-text-recognition-benchmark/demo_func.py \
    --Transformation None --FeatureExtraction ResNet \
    --SequenceModeling None --Prediction CTC \
    --image_folder output/test_image_1/ \
    --saved_model deep-text-recognition-benchmark/None-ResNet-None-CTC.pth \
    --sensitive
```

## Tips for Best Results

1. **Image Quality**: Use high-resolution, well-lit images
2. **Ring Visibility**: Ensure the golden ring takes up most of the image
3. **Centering**: Keep the meter face centered and square in the frame
4. **Clean Surface**: Dirty or damaged rings may reduce accuracy
5. **Angle**: Shoot perpendicular to the meter face to minimize distortion
6. **Threshold Tuning**: Start with defaults (0.7, 0.7, 0.4) and adjust based on results

## Expected Performance

- **Text Detection**: ~5 seconds per image (CPU), ~1-2 seconds per image (GPU)
- **Text Recognition**: ~1 second per text crop (CPU), ~0.2 seconds per crop (GPU)
- **Accuracy**: Works well on clear, legible serial numbers. May struggle with:
  - Severely damaged/dirty rings
  - Unusual fonts
  - Very small text
  - Poor lighting

## Common Issues and Solutions

### Issue: No text regions detected
**Solution**: Lower the thresholds (`--text-threshold 0.5 --link-threshold 0.5 --low-text 0.3`)

### Issue: Too many false positives
**Solution**: Raise the thresholds (`--text-threshold 0.8 --link-threshold 0.8`)

### Issue: Text is upside down in results
**Solution**: The system handles this automatically by testing both orientations and picking the best

### Issue: Serial number split across multiple crops
**Solution**: Try lowering `--link-threshold` to group more characters together

### Issue: Wrong characters recognized
**Solution**: Check image quality, ensure the OCR model supports your character set (add `--sensitive` flag)

## Next Steps

For automated processing, you could:
1. Write a script to parse `log_demo_result.txt` and extract serial numbers
2. Add post-processing to filter out non-serial-number text
3. Implement database storage for tracking serial numbers
4. Build a web interface for uploading images and viewing results

## Getting Help

If you encounter issues:
1. Check that all dependencies are installed correctly
2. Verify the OCR model file exists and is valid
3. Review intermediate images in the output folder
4. Try adjusting thresholds for your specific images
5. Ensure your images are properly formatted (square, centered)

