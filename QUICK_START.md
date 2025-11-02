# Quick Start Guide - Water Meter Serial Number Reader

## TL;DR - Get Started in 5 Minutes

### 1. Install Dependencies
```bash
pip install craft-text-detector fuzzywuzzy python-Levenshtein opencv-python matplotlib numpy tqdm
```

### 2. Download OCR Model
Download `None-ResNet-None-CTC.pth` from [here](https://github.com/clovaai/deep-text-recognition-benchmark#run-demo-with-pretrained-model) and save to:
```
deep-text-recognition-benchmark/None-ResNet-None-CTC.pth
```

### 3. Run on Your Images
```bash
# Single image
python run_complete_pipeline.py your_image.jpg

# Multiple images
python run_complete_pipeline.py data/test_images/
```

### 4. Get Results
The script will display detected text and suggested serial numbers in the terminal.

---

## File Overview

| File | Purpose |
|------|---------|
| `read_water_meter_serial.py` | Main detection script - unwraps golden ring and detects text regions |
| `read_water_meter_example.py` | Simple single-image example |
| `run_complete_pipeline.py` | **Recommended**: Automated full pipeline |
| `HOWTO_WATER_METER.md` | Detailed step-by-step guide |
| `README.md` | Project overview and original documentation |

---

## Common Tasks

### I want to read serial numbers from water meter images

**Easiest way:**
```bash
python run_complete_pipeline.py my_images/
```

**More control:**
1. Edit `read_water_meter_example.py` with your image path
2. Run: `python read_water_meter_example.py`
3. Check output in `output/demo/`

### I'm getting too many/few text detections

Adjust thresholds:
```bash
python read_water_meter_serial.py image.jpg \
    --text-threshold 0.8 \    # Higher = fewer detections
    --link-threshold 0.8 \    # Higher = fewer word groups
    -o output
```

### I want to see what the script is doing

Add `--verbose` flag:
```bash
python read_water_meter_serial.py image.jpg -o output --verbose
```

### My images have text in different positions

Adjust ring boundaries:
```bash
python read_water_meter_serial.py image.jpg \
    --inner-radius 0.4 \      # Inner ring position
    --outer-radius 0.6 \      # Outer ring position
    -o output
```

---

## Expected Output Structure

```
output/
└── your_image_name/
    ├── warped_ring.png      # Golden ring unwrapped to rectangle
    ├── crop_0_0.png         # First detected text region
    ├── crop_0_1.png         # Second detected text region
    └── crop_0_2.png         # Third detected text region
    ...
```

---

## What Gets Detected

Based on the sample images you provided, the system will detect:
- Serial numbers like: `ISKI 200655631`, `ISK-00564554`, `2400606699`, `9781999`, `7965276`
- Any other text visible on the golden ring

The serial number is typically:
- Alphanumeric
- Appears once or twice
- Has highest confidence score

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| No text detected | Lower thresholds: `--text-threshold 0.5 --link-threshold 0.5` |
| Too many false positives | Raise thresholds: `--text-threshold 0.8` |
| Text is cut off | Adjust radii: `--inner-radius 0.4 --outer-radius 0.6` |
| Wrong text recognized | Ensure good image quality and lighting |
| Module not found | Install missing package: `pip install craft-text-detector` |
| OCR model not found | Download from Deep Text Recognition Benchmark repo |

---

## Performance Tips

**For faster processing on GPU:**
1. Install PyTorch with CUDA
2. Add `--cuda` flag: `python read_water_meter_serial.py image.jpg -o output --cuda`

**For better accuracy:**
- Use high-resolution images (minimum 512x512)
- Ensure good lighting
- Keep camera perpendicular to meter face
- Clean the golden ring before photographing

---

## Need More Help?

1. Read the detailed guide: `HOWTO_WATER_METER.md`
2. Check the README: `README.md`
3. Review example scripts: `read_water_meter_example.py`
4. Look at the original demo: `demo.ipynb`

---

## Example Workflow

```bash
# 1. Setup (one time)
pip install craft-text-detector fuzzywuzzy python-Levenshtein opencv-python matplotlib numpy

# 2. Download OCR model
# Go to: https://github.com/clovaai/deep-text-recognition-benchmark
# Download None-ResNet-None-CTC.pth to deep-text-recognition-benchmark/

# 3. Prepare images
mkdir -p data/test_images
# Copy your water meter photos to data/test_images/

# 4. Run the pipeline
python run_complete_pipeline.py data/test_images/

# 5. Review results
# Results shown in terminal + saved in output/ directory
```

That's it! You now have a working water meter serial number reader. 🎉

