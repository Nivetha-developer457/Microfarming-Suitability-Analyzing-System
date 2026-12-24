#!/usr/bin/env python3
"""Test the Late Blight image with backend"""
import subprocess
import json
import sys
from pathlib import Path

image_file = r"d:\Nivetha\Mini Project  2\tomato-late-blight-tomato-1556463954.jpg"

print("="*80)
print("🔍 LATE BLIGHT IMAGE TEST")
print("="*80)

if not Path(image_file).exists():
    print(f"\n❌ Image file not found: {image_file}")
    sys.exit(1)

print(f"\n📸 Image: {Path(image_file).name}")
print(f"   Size: {Path(image_file).stat().st_size / 1024:.1f} KB")
print(f"   Path: {image_file}")

# Use curl to upload
cmd = [
    'curl',
    '-X', 'POST',
    'http://127.0.0.1:5000/api/debug/analyze-plant',
    '-F', f'image=@"{image_file}"',
    '-s'
]

print(f"\n🚀 Uploading to backend at http://127.0.0.1:5000...")

try:
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    
    if result.returncode != 0:
        print(f"❌ Error: {result.stderr}")
        sys.exit(1)
    
    # Parse response
    try:
        response = json.loads(result.stdout)
    except json.JSONDecodeError:
        print(f"❌ Invalid JSON response:")
        print(result.stdout[:500])
        sys.exit(1)
    
    if 'error' in response:
        print(f"❌ Error: {response['error']}")
        if 'traceback' in response:
            print(response['traceback'][:300])
        sys.exit(1)
    
    print(f"\n✅ PREDICTION RESULTS\n")
    print("="*80)
    
    # Top prediction
    top = response['top_prediction']
    conf = response['top_confidence']
    print(f"\n🏆 TOP PREDICTION:")
    print(f"   Class: {top}")
    print(f"   Confidence: {conf}%")
    
    # All predictions
    print(f"\n📊 ALL PREDICTIONS (Top 10):\n")
    print(f"{'Rank':<6} {'Disease Class':<50} {'Confidence':<15}")
    print("-"*80)
    
    for rank, pred in enumerate(response['sorted_predictions'][:10], 1):
        name = pred['class']
        conf_val = pred['confidence']
        bar = "█" * int(conf_val / 3)
        print(f"{rank:<6} {name:<50} {conf_val:>6.1f}% {bar}")
    
    # Diagnostics
    print(f"\n📈 STATISTICS:")
    print(f"   Min: {response['prediction_vector_min']*100:.2f}%")
    print(f"   Max: {response['prediction_vector_max']*100:.2f}%") 
    print(f"   Mean: {response['prediction_vector_mean']*100:.2f}%")
    
    # Check result
    print(f"\n{'='*80}")
    
    if 'late_blight' in top.lower():
        if conf > 70:
            print(f"\n✅ SUCCESS! LATE BLIGHT DETECTED WITH HIGH CONFIDENCE!")
            print(f"   Prediction: {top} ({conf}%)")
        else:
            print(f"\n⚠️  Late Blight detected but confidence is LOW: {conf}%")
    elif 'healthy' in top.lower():
        print(f"\n❌ FAILED - Showing as HEALTHY instead of Late Blight")
        print(f"   Top: {top} ({conf}%)")
        
        # Find actual Late Blight confidence
        for pred in response['sorted_predictions']:
            if 'late_blight' in pred['class'].lower():
                print(f"   Late_blight confidence: {pred['confidence']}%")
                break
    else:
        print(f"\n❓ Detected as: {top} ({conf}%)")
    
    print(f"{'='*80}\n")

except subprocess.TimeoutExpired:
    print(f"❌ Request timed out")
    sys.exit(1)
except FileNotFoundError:
    print(f"❌ curl not found - make sure curl is installed")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
