#!/usr/bin/env python3
"""
Download a Late Blight test image
"""
import urllib.request
import os
from pathlib import Path

# Sample Late Blight images from Plant Village dataset
LATE_BLIGHT_URLS = [
    "https://raw.githubusercontent.com/spMohanty/PlantVillage-Dataset/master/raw/Tomato___Late_blight/0a0f82a5-b73e-4919-8827-93f6c74e17e8___RS_Late.Blight2.6165.100.jpg",
    "https://raw.githubusercontent.com/spMohanty/PlantVillage-Dataset/master/raw/Tomato___Late_blight/5a6fc8c1-2f0b-4f56-906f-62f6e6f36a5a___E.B_Early.Blight9227.jpg",
    "https://raw.githubusercontent.com/spMohanty/PlantVillage-Dataset/master/raw/Tomato___Late_blight/0a98d9ad-e8fd-4f46-923b-c76f26a3e95e___RS_Late.Blight3.5916.jpg"
]

output_dir = Path(".")
output_path = output_dir / "late_blight_test.jpg"

print("📥 Downloading Late Blight test image...")

for i, url in enumerate(LATE_BLIGHT_URLS):
    try:
        print(f"   Trying URL {i+1}/3...")
        urllib.request.urlretrieve(url, str(output_path))
        
        # Check if file is valid
        if output_path.stat().st_size > 10000:  # At least 10KB
            print(f"✅ Downloaded: {output_path.name}")
            print(f"   Size: {output_path.stat().st_size / 1024:.1f} KB")
            print(f"\n🚀 Now run:")
            print(f"   python test_predictions.py late_blight_test.jpg")
            break
        else:
            print(f"   File too small, trying next...")
            output_path.unlink()
    except Exception as e:
        print(f"   Failed: {e}")
        continue
else:
    print("❌ Could not download image")
    print("\n💡 Alternative: Find a Late Blight image online and save as 'late_blight_test.jpg'")
