#!/usr/bin/env python3
"""Test and debug Late Blight prediction"""
import requests
import json
from pathlib import Path

image_path = r'd:\Nivetha\Mini Project  2\tomato-late-blight-tomato-1556463954.jpg'

print("="*80)
print("🔍 DETAILED LATE BLIGHT TEST")
print("="*80)

try:
    with open(image_path, 'rb') as f:
        files = {'image': f}
        data = {'plant_type': 'tomato'}
        print(f"\n🚀 Sending to: http://127.0.0.1:5000/api/analyze-plant")
        response = requests.post('http://127.0.0.1:5000/api/analyze-plant', files=files, data=data, timeout=30)
    
    if response.status_code == 200:
        result = response.json()
        
        print(f"\n✅ FULL RESPONSE:\n")
        print(json.dumps(result, indent=2))
        
        # Extract key info
        print(f"\n{'='*80}")
        print(f"TOP PREDICTION: {result.get('diseaseDetected')}")
        print(f"CONFIDENCE: {result.get('confidenceScore')}%")
        print(f"STATUS: {result.get('healthStatus')}")
        
        # Show top scores
        if 'topScores' in result:
            print(f"\nTOP 3 SCORES:")
            for disease, conf in sorted(result['topScores'].items(), key=lambda x: x[1], reverse=True)[:3]:
                print(f"  {disease}: {conf}%")
        
        # Show alternatives
        if 'alternatives' in result:
            print(f"\nALTERNATIVES:")
            for alt in result['alternatives']:
                print(f"  {alt['disease']}: {alt['confidence']}%")
        
        # Check if this is correct
        disease_name = result.get('diseaseDetected', '').lower()
        if 'late' in disease_name and 'blight' in disease_name:
            print(f"\n{'='*80}")
            print(f"✅ CORRECT: Late Blight Detected!")
            print(f"{'='*80}")
        elif 'healthy' in disease_name:
            print(f"\n{'='*80}")
            print(f"❌ WRONG: Detected as Healthy instead of Late Blight")
            print(f"   This means the model is NOT trained properly")
            print(f"{'='*80}")
        else:
            print(f"\n{'='*80}")
            print(f"❓ Unexpected result: {disease_name}")
            print(f"{'='*80}")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
