"""
Package the Medical Waste 4.0 dataset into a compact zip file for fast Google Colab upload.
Extracts the 1,415 high-resolution RGB images across all 13 classes into standard ImageFolder format:
  medical_waste_4/
    gauze/
    glove_pair_latex/
    ...
    urine_bag/
"""

import os
import zipfile
from tqdm import tqdm

SOURCE_DIR = r"c:\Users\kastu\Downloads\SmartMedWasteAI-website (1)\dataset\Medical Waste 4.0"
OUTPUT_ZIP = r"c:\Users\kastu\Downloads\SmartMedWasteAI-website (1)\medical_waste_4_rgb.zip"

def package_rgb_dataset():
    print(f"Scanning dataset from: {SOURCE_DIR}")
    classes = [d for d in os.listdir(SOURCE_DIR) if os.path.isdir(os.path.join(SOURCE_DIR, d))]
    
    rgb_files = []
    for c in sorted(classes):
        p = os.path.join(SOURCE_DIR, c)
        for f in os.listdir(p):
            # Only include RGB images (exclude stereo _l.png and _r.png)
            if not f.endswith("_l.png") and not f.endswith("_r.png") and f.lower().endswith((".jpg", ".jpeg", ".png")):
                rgb_files.append((os.path.join(p, f), f"medical_waste_4/{c}/{f}"))
                
    print(f"Found {len(rgb_files)} RGB images across {len(classes)} classes.")
    print(f"Creating archive: {OUTPUT_ZIP} ...")
    
    with zipfile.ZipFile(OUTPUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zipf:
        for src_path, arcname in rgb_files:
            zipf.write(src_path, arcname=arcname)
            
    size_mb = os.path.getsize(OUTPUT_ZIP) / (1024 * 1024)
    print(f"Successfully packaged dataset! Archive size: {size_mb:.2f} MB")
    print(f"Location: {OUTPUT_ZIP}")

if __name__ == "__main__":
    package_rgb_dataset()
