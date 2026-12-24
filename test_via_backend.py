#!/usr/bin/env python3
"""
Test Late Blight image via backend debug endpoint
"""
import requests
import json
from pathlib import Path

BACKEND_URL = "http://127.0.0.1:5000"
DEBUG_ENDPOINT = f"{BACKEND_URL}/api/debug/analyze-plant"

# First, we need to save the image
# For testing purposes, let me create a simple test

print("="*80)
print("🔍 LATE BLIGHT IMAGE TEST VIA BACKEND")
print("="*80)

# The image was uploaded - let me check if it's saved
image_file = "late_blight_uploaded.jpg"

if not Path(image_file).exists():
    print(f"\n⚠️  Image file not found at: {image_file}")
    print(f"   Please ensure the uploaded image is saved.")
    print(f"   Expected path: d:\\Nivetha\\Mini Project 2\\{image_file}")
    
    import sys
    sys.exit(1)

print(f"\n📸 Testing image: {image_file}")
print(f"   Size: {Path(image_file).stat().st_size / 1024:.1f} KB")

try:
    print(f"\n🚀 Sending to backend: {DEBUG_ENDPOINT}")
    
    with open(image_file, 'rb') as f:
        files = {'image': f}
        response = requests.post(DEBUG_ENDPOINT, files=files, timeout=30)
    
    if response.status_code != 200:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
    else:
        result = response.json()
        
        print(f"\n✅ PREDICTIONS RECEIVED!\n")
        print(f"{'='*80}")
        
        # Top prediction
        print(f"🏆 TOP PREDICTION:")
        print(f"   Class: {result['top_prediction']}")
        print(f"   Confidence: {result['top_confidence']}%\n")
        
        # All predictions
        print(f"📊 ALL PREDICTIONS (sorted):\n")
        print(f"{'Rank':<6} {'Disease Class':<50} {'Confidence':<15}")
        print(f"{'-'*80}")
        
        for rank, pred in enumerate(result['sorted_predictions'], 1):
            class_name = pred['class']
            conf = pred['confidence']
            bar = "█" * int(conf / 2)
            print(f"{rank:<6} {class_name:<50} {conf:>6.2f}% {bar}")
        
        # Statistics
        print(f"\n📈 STATISTICS:")
        print(f"   Min: {result['prediction_vector_min']*100:.2f}%")
        print(f"   Max: {result['prediction_vector_max']*100:.2f}%")
        print(f"   Mean: {result['prediction_vector_mean']*100:.2f}%")
        
        # Check result
        print(f"\n{'='*80}")
        top_name = result['top_prediction'].lower()
        
        if 'late_blight' in top_name and result['top_confidence'] > 70:
            print(f"✅ LATE BLIGHT DETECTED CORRECTLY! ({result['top_confidence']}%)")
        elif 'late_blight' in top_name:
            print(f"⚠️  Late Blight detected but low confidence: {result['top_confidence']}%")
        else:
            print(f"❌ NOT DETECTED AS LATE BLIGHT")
            print(f"   Got: {result['top_prediction']} ({result['top_confidence']}%)")
        
        print(f"{'='*80}\n")

except requests.exceptions.ConnectionError:
    print(f"❌ Backend not responding at {BACKEND_URL}")
    print(f"   Start backend: python MP-2/backend/app.py")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
