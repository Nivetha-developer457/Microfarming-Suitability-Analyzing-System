#!/usr/bin/env python3
"""Test Late Blight image with Flask backend"""
import requests
import json
from pathlib import Path

image_path = r'd:\Nivetha\Mini Project  2\tomato-late-blight-tomato-1556463954.jpg'

print("="*80)
print("🔍 LATE BLIGHT TEST - Using Flask Backend")
print("="*80)
print(f"\n📸 Image: {Path(image_path).name}")
print(f"   Size: {Path(image_path).stat().st_size / 1024:.1f} KB")

try:
    with open(image_path, 'rb') as f:
        files = {'image': f}
        data = {'plant_type': 'tomato'}
        print(f"\n🚀 Uploading to: http://127.0.0.1:5000/api/analyze-plant")
        response = requests.post('http://127.0.0.1:5000/api/analyze-plant', files=files, data=data, timeout=30)
    
    print(f"\nStatus: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✅ PREDICTION RECEIVED\n")
        print("="*80)
        print(f"\n🏆 TOP PREDICTION:")
        print(f"   Status: {result.get('healthStatus', 'N/A')}")
        print(f"   Disease: {result.get('diseaseDetected', 'N/A')}")
        print(f"   Confidence: {result.get('confidenceScore', 'N/A')}")
        
        additional = result.get('additionalInfo', '')
        if additional:
            print(f"\n📝 Details: {additional[:300]}")
        
        # Check if Late Blight was detected
        disease = str(result.get('diseaseDetected', '')).lower()
        if 'late' in disease and 'blight' in disease:
            conf = result.get('confidenceScore', 0)
            print(f"\n{'='*80}")
            print(f"✅ SUCCESS! Late Blight Detected!")
            print(f"   Confidence: {conf}")
            print(f"{'='*80}\n")
        elif 'healthy' in disease:
            print(f"\n{'='*80}")
            print(f"❌ PROBLEM: Detected as Healthy instead of Late Blight")
            print(f"{'='*80}\n")
        else:
            print(f"\n{'='*80}")
            print(f"❓ Detected as: {disease}")
            print(f"{'='*80}\n")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text[:500])
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
