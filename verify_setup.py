"""
Verify that all dependencies and models are properly installed
"""

import sys
import os

def check_module(module_name, import_name=None):
    """Check if a module can be imported"""
    if import_name is None:
        import_name = module_name
    try:
        __import__(import_name)
        return True, None
    except ImportError as e:
        return False, str(e)


def check_file(filepath):
    """Check if a file exists"""
    return os.path.exists(filepath), None


def main():
    print("="*80)
    print("Water Meter OCR Setup Verification")
    print("="*80)
    
    all_ok = True
    
    # Check Python version
    print(f"\n✓ Python version: {sys.version.split()[0]}")
    
    # Check required modules
    print("\nChecking required modules...")
    modules = [
        ("craft_text_detector", "craft_text_detector"),
        ("opencv", "cv2"),
        ("numpy", "numpy"),
        ("matplotlib", "matplotlib"),
        ("torch", "torch"),
        ("fuzzywuzzy", "fuzzywuzzy"),
        ("tqdm", "tqdm"),
    ]
    
    for module_name, import_name in modules:
        success, error = check_module(module_name, import_name)
        if success:
            print(f"  ✓ {module_name}")
        else:
            print(f"  ✗ {module_name}: {error}")
            all_ok = False
            print(f"    Fix: pip install {module_name}")
    
    # Check python-Levenshtein (optional but recommended)
    print("\nChecking optional modules...")
    success, _ = check_module("Levenshtein", "Levenshtein")
    if success:
        print("  ✓ python-Levenshtein (for faster fuzzy matching)")
    else:
        print("  ! python-Levenshtein not found (slower fuzzy matching)")
        print("    Fix: pip install python-Levenshtein")
    
    # Check OCR model
    print("\nChecking OCR model...")
    model_path = "deep-text-recognition-benchmark/None-ResNet-None-CTC.pth"
    success, _ = check_file(model_path)
    if success:
        size_mb = os.path.getsize(model_path) / (1024 * 1024)
        print(f"  ✓ OCR model found: {model_path}")
        print(f"    Size: {size_mb:.1f} MB")
    else:
        print(f"  ✗ OCR model not found: {model_path}")
        print("    Download from: https://github.com/clovaai/deep-text-recognition-benchmark")
        all_ok = False
    
    # Check project files
    print("\nChecking project files...")
    project_files = [
        "read_water_meter_serial.py",
        "read_water_meter_example.py",
        "run_complete_pipeline.py",
        "image_processing.py",
        "utils.py",
        "deep-text-recognition-benchmark/demo_func.py",
    ]
    
    for file in project_files:
        success, _ = check_file(file)
        if success:
            print(f"  ✓ {file}")
        else:
            print(f"  ✗ Missing: {file}")
            all_ok = False
    
    # Check CUDA availability
    print("\nChecking GPU support...")
    try:
        import torch
        if torch.cuda.is_available():
            print(f"  ✓ CUDA available: {torch.cuda.get_device_name(0)}")
        else:
            print("  ! CUDA not available (will use CPU - slower)")
    except:
        print("  ! Could not check CUDA status")
    
    # Summary
    print("\n" + "="*80)
    if all_ok:
        print("✓ Setup verification complete! Everything looks good.")
        print("\nYou can now run:")
        print("  python run_complete_pipeline.py data/test_images/")
    else:
        print("✗ Setup incomplete. Please fix the issues above.")
        print("\nQuick fix commands:")
        print("  pip install craft-text-detector opencv-python numpy matplotlib torch fuzzywuzzy tqdm python-Levenshtein")
        print("  # Download None-ResNet-None-CTC.pth to deep-text-recognition-benchmark/")
    print("="*80)


if __name__ == '__main__':
    main()

