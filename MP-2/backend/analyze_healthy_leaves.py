#!/usr/bin/env python3
"""
Analyze Healthy Tomato Leaves from Dataset
===========================================
Helps understand the healthy leaf baseline that will be used for training
to reject non-tomato leaves effectively.
"""

import os
import sys
from pathlib import Path
import numpy as np
from collections import defaultdict

try:
    from PIL import Image
except ImportError:
    print("❌ Pillow not installed. Install with: pip install Pillow")
    sys.exit(1)

def analyze_leaf_image(image_path):
    """Extract color and texture features from leaf"""
    try:
        img = Image.open(image_path).convert('RGB')
        img_small = img.resize((150, 150))
        
        # Convert to HSV for color analysis
        img_hsv = img_small.convert('HSV')
        hsv_array = np.array(img_hsv, dtype=np.float32)
        
        h, s, v = hsv_array[:,:,0], hsv_array[:,:,1], hsv_array[:,:,2]
        
        # Green coverage (tomato leaf characteristic)
        green_mask = (h > 20) & (h < 120) & (s > 25)
        green_ratio = np.mean(green_mask)
        
        # Disease spots (brown/yellow)
        disease_mask = ((h >= 10) & (h <= 35) & (s > 50))
        disease_ratio = np.mean(disease_mask)
        
        return {
            'file': Path(image_path).name,
            'green_ratio': float(green_ratio),
            'disease_ratio': float(disease_ratio),
            'avg_hue': float(np.mean(h)),
            'avg_sat': float(np.mean(s)),
            'avg_val': float(np.mean(v)),
            'size': img.size,
            'valid': True
        }
    except Exception as e:
        return {'file': Path(image_path).name, 'valid': False, 'error': str(e)}

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)

def find_dataset():
    """Find extracted dataset directory"""
    # Check common locations
    search_paths = [
        Path.cwd() / 'tomatoleaf',
        Path.cwd() / 'dataset' / 'tomatoleaf',
        Path.home() / 'Downloads' / 'tomatoleaf',
    ]
    
    for path in search_paths:
        if path.exists() and any(path.iterdir()):
            # Check if it has subdirectories (disease classes)
            subdirs = [d for d in path.iterdir() if d.is_dir()]
            if subdirs:
                return path
    
    return None

def analyze_dataset(dataset_path):
    """Analyze all images in dataset"""
    dataset_path = Path(dataset_path)
    
    print_header("🍅 ANALYZING DATASET FOR HEALTHY LEAF BASELINE")
    print(f"\nDataset location: {dataset_path}\n")
    
    # Find disease classes
    class_dirs = sorted([d for d in dataset_path.iterdir() if d.is_dir()])
    
    if not class_dirs:
        print("❌ No disease class directories found in dataset")
        return
    
    print(f"📂 Found {len(class_dirs)} disease classes:\n")
    
    class_data = {}
    
    for class_dir in class_dirs:
        class_name = class_dir.name
        images = list(class_dir.glob('*.jpg')) + list(class_dir.glob('*.jpeg')) + list(class_dir.glob('*.png'))
        
        if not images:
            continue
        
        print(f"{'💚' if 'healthy' in class_name.lower() else '🔴'} {class_name}")
        print(f"   📊 Images: {len(images)}")
        
        # Analyze first 20 images
        features_list = []
        for img_path in images[:20]:
            features = analyze_leaf_image(str(img_path))
            if features.get('valid'):
                features_list.append(features)
        
        if features_list:
            avg_green = np.mean([f['green_ratio'] for f in features_list])
            avg_disease = np.mean([f['disease_ratio'] for f in features_list])
            avg_hue = np.mean([f['avg_hue'] for f in features_list])
            avg_sat = np.mean([f['avg_sat'] for f in features_list])
            avg_val = np.mean([f['avg_val'] for f in features_list])
            
            class_data[class_name] = {
                'green_ratio': avg_green,
                'disease_ratio': avg_disease,
                'avg_hue': avg_hue,
                'avg_sat': avg_sat,
                'avg_val': avg_val,
                'image_count': len(images)
            }
            
            print(f"   🟢 Green: {avg_green*100:.1f}%  |  🟤 Disease: {avg_disease*100:.1f}%")
            print(f"   🎨 Hue: {avg_hue:.0f}  |  💫 Saturation: {avg_sat:.0f}  |  ☀️  Value: {avg_val:.0f}")
            print()
    
    # Show comparison
    if class_data:
        print_header("📊 CROSS-CLASS ANALYSIS")
        
        # Find healthy class
        healthy_key = None
        for key in class_data.keys():
            if 'healthy' in key.lower():
                healthy_key = key
                break
        
        if healthy_key:
            healthy_profile = class_data[healthy_key]
            print(f"\n✅ HEALTHY TOMATO LEAF PROFILE (ANCHOR):\n")
            print(f"   🟢 Green Coverage: {healthy_profile['green_ratio']*100:.1f}% ← KEY FEATURE")
            print(f"   🟤 Disease Spots: {healthy_profile['disease_ratio']*100:.1f}%")
            print(f"   🎨 Hue: {healthy_profile['avg_hue']:.0f} (green range: 20-100)")
            print(f"   💫 Saturation: {healthy_profile['avg_sat']:.0f}")
            print(f"   ☀️  Brightness: {healthy_profile['avg_val']:.0f}")
            
            print(f"\n🔍 HOW THIS HELPS REJECT NON-TOMATO:\n")
            
            for class_name, profile in sorted(class_data.items()):
                if 'healthy' in class_name.lower():
                    continue
                
                green_diff = healthy_profile['green_ratio'] - profile['green_ratio']
                disease_diff = profile['disease_ratio'] - healthy_profile['disease_ratio']
                hue_diff = abs(healthy_profile['avg_hue'] - profile['avg_hue'])
                
                print(f"   {class_name}:")
                if green_diff > 0.15:
                    print(f"      ✅ Less green ({green_diff*100:+.1f}%) → Can reject!")
                if disease_diff > 0.10:
                    print(f"      ✅ More disease ({disease_diff*100:+.1f}%) → Can detect!")
                if hue_diff > 20:
                    print(f"      ✅ Different hue ({hue_diff:+.0f}) → Can distinguish!")
        
        print(f"\n" + "=" * 70)
        print(f"✨ The model will use healthy leaf as ANCHOR to learn tomato features")
        print(f"✨ This ensures strong rejection of non-tomato plants!")
        print(f"=" * 70)

def main():
    print("\n" + "🍅" * 35)
    print("HEALTHY TOMATO LEAF DATASET ANALYZER")
    print("🍅" * 35)
    
    if len(sys.argv) > 1:
        dataset_path = sys.argv[1]
    else:
        dataset_path = find_dataset()
        if not dataset_path:
            print("\n❌ Dataset not found!")
            print("\n📁 Please extract tomatoleaf.zip first, then:")
            print("   cd path/to/extracted/tomatoleaf")
            print("   python analyze_healthy_leaves.py")
            return
    
    analyze_dataset(dataset_path)
    
    print("\n" + "=" * 70)
    print("✅ Analysis complete!")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
