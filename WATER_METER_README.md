# Water Meter Serial Number Reader

## 🎯 Purpose

This tool extracts serial numbers from the golden ring on water meters using advanced OCR techniques. It was adapted from a brass ring classification system to work with circular text on curved metal surfaces.

## 📋 What You Get

Complete pipeline for reading serial numbers from water meter images:
- **Text Detection**: Finds all text regions on the golden ring
- **Text Recognition**: Uses deep learning OCR to read the text
- **Automatic Processing**: Run everything in one command
- **Batch Support**: Process multiple images at once

## 🚀 Quick Start (3 Steps)

### 1. Install Dependencies
```bash
pip install craft-text-detector fuzzywuzzy python-Levenshtein opencv-python matplotlib numpy tqdm
```

### 2. Download OCR Model
Download `None-ResNet-None-CTC.pth` from [Deep Text Recognition Benchmark](https://github.com/clovaai/deep-text-recognition-benchmark#run-demo-with-pretrained-model) and save to:
```
deep-text-recognition-benchmark/None-ResNet-None-CTC.pth
```

### 3. Run on Your Images
```bash
python run_complete_pipeline.py data/test_images/
```

## 📁 File Guide

| File | Use This When... |
|------|-----------------|
| `run_complete_pipeline.py` | **You want the easiest solution** - processes everything automatically |
| `read_water_meter_serial.py` | You only want text detection (no OCR) |
| `read_water_meter_example.py` | You want to customize the workflow |
| `QUICK_START.md` | You want a brief overview |
| `HOWTO_WATER_METER.md` | You want detailed step-by-step instructions |
| `README.md` | You want project overview and background |

## 🔧 Basic Usage Examples

### Single Image
```bash
python run_complete_pipeline.py your_water_meter.jpg
```

### Multiple Images
```bash
python run_complete_pipeline.py data/test_images/
```

### With Custom Output Directory
```bash
python run_complete_pipeline.py images/ results/
```

### Custom Configuration
```bash
python read_water_meter_serial.py image.jpg \
    -o output \
    --text-threshold 0.7 \
    --link-threshold 0.7 \
    --low-text 0.4 \
    --inner-radius 0.5 \
    --outer-radius 0.5 \
    --verbose
```

## 📊 What to Expect

### Input
- Water meter image(s) showing the golden ring
- Square, centered images work best
- Minimum 512x512 resolution recommended

### Output
```
output/
└── image_name/
    ├── warped_ring.png      # Unwrapped golden ring
    ├── crop_0_0.png         # First text region
    ├── crop_0_1.png         # Second text region
    └── ...
```

### Results
Terminal output showing:
- Detected text regions
- OCR predictions with confidence scores
- Suggested serial numbers

## ⚙️ Configuration Guide

### Adjust Text Detection Sensitivity

**Too many false detections:**
```bash
python read_water_meter_serial.py image.jpg \
    --text-threshold 0.8 \
    --link-threshold 0.8
```

**Missing text:**
```bash
python read_water_meter_serial.py image.jpg \
    --text-threshold 0.5 \
    --link-threshold 0.5 \
    --low-text 0.3
```

### Adjust Ring Boundaries

**Text cut off at edges:**
```bash
python read_water_meter_serial.py image.jpg \
    --inner-radius 0.4 \
    --outer-radius 0.6
```

## 🎯 How It Works

```
┌─────────────────┐
│ Water Meter     │
│    Image        │
└────────┬────────┘
         │
         ▼
┌─────────────────────┐
│ Polar Unwrapping    │ ← Converts circle to rectangle
│ (Transform ring)    │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│ CRAFT Detection     │ ← Finds text regions
│ (Find text boxes)   │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│ Extract Crops       │ ← Creates individual text images
│ (Save crops)        │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│ Deep Text OCR       │ ← Reads the text
│ (Recognize text)    │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│ Results + Summary   │ ← Shows serial numbers
└─────────────────────┘
```

## 📈 Performance

| Hardware | Speed | Best For |
|----------|-------|----------|
| CPU | ~5-6 sec/image | Testing, low volume |
| GPU | ~1-2 sec/image | Production, high volume |

**Accuracy:** Works well on clear, legible serial numbers.

## 🔍 Troubleshooting

| Problem | Quick Fix |
|---------|-----------|
| No text detected | Lower thresholds: `--text-threshold 0.5` |
| Too many false positives | Raise thresholds: `--text-threshold 0.8` |
| Text cut off | Adjust radii: `--inner-radius 0.4` |
| Wrong text | Check image quality and lighting |
| Module errors | `pip install craft-text-detector` |
| Model not found | Download None-ResNet-None-CTC.pth |

## 💡 Tips for Best Results

1. **Image Quality**: Use clear, well-lit photos
2. **Resolution**: Minimum 512x512, higher is better
3. **Angle**: Shoot perpendicular to meter face
4. **Centering**: Keep the ring centered and square
5. **Clean Surface**: Clean the golden ring before photographing
6. **Lighting**: Avoid glare and shadows on the ring

## 🎓 Example Serial Numbers Detected

From your sample images, the system successfully detects:
- `ISKI 200655631`
- `ISK-00564554`
- `2400606699`
- `9781999`
- `7965276`
- `ASKI 7965276`

## 📚 Learn More

- **Quick start**: `QUICK_START.md` (5 min read)
- **Detailed guide**: `HOWTO_WATER_METER.md` (complete instructions)
- **Project info**: `README.md` (overview and background)
- **Examples**: `read_water_meter_example.py` (working code)

## 🔗 Dependencies

- **CRAFT**: Character Region Awareness For Text detection
- **Deep Text Recognition Benchmark**: State-of-the-art OCR
- **OpenCV**: Image processing
- **PyTorch**: Deep learning framework
- **NumPy, Matplotlib**: Numerical and visualization tools

## 📝 License

Original project by Andrew Wang. Adapted for water meter serial number reading.

## 🤝 Support

Need help? Check:
1. Quick reference: `QUICK_START.md`
2. Detailed guide: `HOWTO_WATER_METER.md`
3. Example code: `read_water_meter_example.py`
4. Troubleshooting section above

## 🚦 Next Steps

1. **Test it**: Run `python run_complete_pipeline.py data/test_images/`
2. **Review results**: Check output directory for detected text
3. **Tune parameters**: Adjust thresholds for your images
4. **Scale up**: Process large batches of images
5. **Integrate**: Build into your workflow or database

---

**Ready to get started?** → Read `QUICK_START.md`

**Want more details?** → Read `HOWTO_WATER_METER.md`

**Need examples?** → Check `read_water_meter_example.py`

