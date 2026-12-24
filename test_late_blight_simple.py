#!/usr/bin/env python3
"""
Simple Late Blight test - uses curl instead of Python libraries
"""
import subprocess
import json
import sys
from pathlib import Path

image_file = "late_blight_uploaded.jpg"

print("="*80)
print("🔍 LATE BLIGHT IMAGE TEST")
print("="*80)

if not Path(image_file).exists():
    print(f"\n❌ Image file not found: {image_file}")
    print(f"\n📝 To use this script:")
    print(f"   1. Save the Late Blight image as: {image_file}")
    print(f"   2. Place it in: d:\\Nivetha\\Mini Project 2\\")
    print(f"   3. Run this script again")
    sys.exit(1)

print(f"\n📸 Image: {image_file}")
print(f"   Size: {Path(image_file).stat().st_size / 1024:.1f} KB")

# Use curl to upload
cmd = [
    'curl',
    '-X', 'POST',
    'http://127.0.0.1:5000/api/debug/analyze-plant',
    '-F', f'image=@{image_file}',
    '-s'
]

print(f"\n🚀 Uploading to backend...")
try:
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    
    if result.returncode != 0:
        print(f"❌ Error: {result.stderr}")
        sys.exit(1)
    
    # Parse response
    response = json.loads(result.stdout)
    
    if 'error' in response:
        print(f"❌ Error: {response['error']}")
        sys.exit(1)
    
    print(f"\n✅ PREDICTION RESULTS\n")
    print(f"{'='*80}")
    
    # Top prediction
    top = response['top_prediction']
    conf = response['top_confidence']
    print(f"\n🏆 TOP PREDICTION:")
    print(f"   Class: {top}")
    print(f"   Confidence: {conf}%")
    
    # All predictions
    print(f"\n📊 ALL PREDICTIONS:\n")
    print(f"{'Rank':<6} {'Disease':<50} {'Confidence':<15}")
    print(f"{'-'*80}")
    
    for rank, pred in enumerate(response['sorted_predictions'], 1):
        name = pred['class']
        conf_val = pred['confidence']
        bar = "█" * int(conf_val / 3)
        print(f"{rank:<6} {name:<50} {conf_val:>6.1f}% {bar}")
    
    # Check result
    print(f"\n{'='*80}")
    
    if 'late_blight' in top.lower():
        print(f"✅ LATE BLIGHT DETECTED! ({conf}%)")
    elif 'healthy' in top.lower():
        print(f"❌ Showing as HEALTHY (not detected)")
    else:
        print(f"❓ Detected as: {top}")
    
    print(f"{'='*80}\n")

except FileNotFoundError:
    print(f"❌ curl not found. Using alternative...")
    print(f"   Try uploading via web interface instead:")
    print(f"   → http://localhost:5173 → Plant Health")

except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
