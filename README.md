# OCR for Brass Ring Text Recognition

This project provides tools for reading text from circular brass rings using scene text detection and recognition. Originally developed for ammunition case identification, it has been adapted for reading serial numbers on water meter golden rings.

## Quick Start: Reading Water Meter Serial Numbers

### Prerequisites

1. **Install CRAFT text detector**:
   ```bash
   pip install craft-text-detector
   ```

2. **Download text recognition model**: 
   - Get `None-ResNet-None-CTC.pth` from [Deep Text Recognition Benchmark](https://github.com/clovaai/deep-text-recognition-benchmark#run-demo-with-pretrained-model)
   - Place it in `deep-text-recognition-benchmark/` folder

3. **Install additional dependencies**:
   ```bash
   pip install fuzzywuzzy python-Levenshtein opencv-python matplotlib numpy
   ```

### Usage

#### Option 1: Simple Example Script

1. Update `read_water_meter_example.py` with your image path
2. Run:
   ```bash
   python read_water_meter_example.py
   ```

This will:
- Load your water meter image
- Warp the golden ring to a rectangle
- Detect text regions using CRAFT
- Save text crops for OCR processing

#### Option 2: Command Line Tool

Process a single image:
```bash
python read_water_meter_serial.py path/to/image.jpg -o output --verbose
```

Process all images in a directory:
```bash
python read_water_meter_serial.py data/test_images/ -o output --verbose
```

With custom thresholds:
```bash
python read_water_meter_serial.py image.jpg \
    --text-threshold 0.7 \
    --link-threshold 0.7 \
    --low-text 0.4 \
    --inner-radius 0.5 \
    --outer-radius 0.5 \
    -o output
```

#### Option 3: Complete Automated Pipeline (Recommended)

Run everything in one command:

```bash
python run_complete_pipeline.py data/test_images/
```

This automatically:
1. Detects text regions
2. Runs OCR on all detected crops
3. Displays a summary with suggested serial numbers

For a single image:
```bash
python run_complete_pipeline.py image.jpg output/
```

#### Option 4: Manual Step-by-Step

If you want more control:

```bash
# 1. Detect text regions
python read_water_meter_serial.py data/test_images/ -o output

# 2. Run OCR on detected text crops
python deep-text-recognition-benchmark/demo_func.py \
    --Transformation None --FeatureExtraction ResNet \
    --SequenceModeling None --Prediction CTC \
    --image_folder output/your_image_name/ \
    --saved_model deep-text-recognition-benchmark/None-ResNet-None-CTC.pth \
    --sensitive

# 3. Check results in log_demo_result.txt
cat log_demo_result.txt
```

### Parameters Explained

- `--text-threshold` (0.7): Confidence threshold for text detection
- `--link-threshold` (0.7): Threshold for linking characters into words
- `--low-text` (0.4): Lower bound for text regions
- `--inner-radius` (0.5): Inner ring radius as ratio of image size
- `--outer-radius` (0.5): Outer ring radius as ratio of image size

**Adjust these based on your images:**
- Too many false detections: increase `text-threshold`
- Missing text regions: decrease `text-threshold` or `link-threshold`
- Text cut off in warped image: adjust `inner-radius` and `outer-radius`

---

## Original Methods (Ammunition Case Classification)

We are given square, centered images of brass rings, such as below:

![](docs/demo_test_images.png)

The following methodology consists of 4 stages:

- Image pre-processing
- Scene text detection
- Scene text recognition
- Word matching

First warp image from polar coordinates to obtain rectangular images. Then detect area of least activity along the rectangle length and wrap rectangle to not cut off any characters. See below for example outputs. Note how some text is upside down.

![](docs/demo_test_warped.png)

Then we pass the rectangles through the [CRAFT text detector](https://github.com/fcakyon/craft-text-detector) to give bounding boxes of what the model considers "words". The three thresholds given change how likely characters are to exist and how likely characters are to be grouped into words. See example crops below. Note that there is still arbitrary orientation of the crops. Out of all the stages in the method, CRAFT performs the worst (it should get better once you tune the hyperparameters, although there must be better and faster alternatives out there).

<p float="left">
  <img src="docs/text_crop_1.png" width="100" />
  <img src="docs/text_crop_2.png" width="100" />
  <img src="docs/text_crop_3.png" width="100" />
  <img src="docs/text_crop_4.png" width="100" />
  <img src="docs/text_crop_5.png" width="100" />
  <img src="docs/text_crop_6.png" width="100" />
</p>


Then we pass the crops through the [4-stage scene text recognition pipeline](https://github.com/clovaai/deep-text-recognition-benchmark). We don't need their pre-processing stage nor their corpus likelihood model, since the output text isn't standard English. Then we detect the best orientation for each segment by comparing confidences, and also pass the segments through a hardcoded rulebook - for example, `NIM` should always return `WIN`. We collect these segments into a bag of words for each image.

Finally, we run word matching. For each image, get all permutations of its bag of words, and compare each permutation with all given `classes=["winusa556mm", "winnt556mm", "hornadynato556", "hornady223mm", "frontier223rem", "fc223rem"]` using fuzzy word matching. Keep best match for each image, and for any score that is less than a given threshold, return `REJECT` signifying OOD _or_ failure. See below for an example output dataframe.

![](docs/demo_test_results.png)

where the first row is original filename, second row is class predictions, and third row is the matching score.


### Notes
See inline comments in [demo](demo.ipynb) for notes on inference time.