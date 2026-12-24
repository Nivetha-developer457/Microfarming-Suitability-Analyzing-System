#!/usr/bin/env python3
"""
🔍 LOCAL PREDICTION DEBUG SCRIPT
Upload your diseased image to this script to see detailed predictions
from the backend API with confidence scores for all 10 diseases.

Usage:
    python test_predictions.py image.jpg
    
Or run without arguments and it will prompt you to select an image.
"""

import requests
import json
import sys
from pathlib import Path

# Backend URL  
BACKEND_URL = "http://127.0.0.1:5000"
DEBUG_ENDPOINT = f"{BACKEND_URL}/api/debug/analyze-plant"

def test_prediction(image_path):
    """Upload image to backend debug endpoint and show all predictions"""
    
    image_path = Path(image_path)
    
    if not image_path.exists():
        print(f"❌ File not found: {image_path}")
        return False
    
    print(f"\n📸 Testing image: {image_path.name}")
    print(f"   Size: {image_path.stat().st_size / 1024:.1f} KB")
    
    try:
        # Upload to debug endpoint
        print(f"\n🚀 Sending to: {DEBUG_ENDPOINT}")
        with open(image_path, 'rb') as f:
            files = {'image': f}
            response = requests.post(DEBUG_ENDPOINT, files=files, timeout=30)
        
        if response.status_code != 200:
            print(f"❌ Error: {response.status_code}")
            print(response.text)
            return False
        
        result = response.json()
        
        # Display results
        print(f"\n✅ Predictions received!")
        print(f"\n🏆 TOP PREDICTION:")
        print(f"   Class: {result['top_prediction']}")
        print(f"   Confidence: {result['top_confidence']}%")
        
        # Check for warning signs
        if result.get('is_uniform_predictions'):
            print(f"\n⚠️  WARNING: All predictions are uniform (<15%)")
            print(f"   This may indicate the model is NOT properly trained!")
        
        print(f"\n📊 ALL PREDICTIONS (sorted by confidence):")
        print(f"{'Rank':<6} {'Disease Class':<50} {'Confidence':<15}")
        print("="*75)
        
        for rank, pred in enumerate(result['sorted_predictions'], 1):
            class_name = pred['class']
            conf = pred['confidence']
            bar = "█" * int(conf / 2)  # Visual bar
            print(f"{rank:<6} {class_name:<50} {conf:>6.2f}% {bar}")
        
        # Statistics
        print(f"\n📈 STATISTICS:")
        print(f"   Min confidence: {result['prediction_vector_min']*100:.2f}%")
        print(f"   Max confidence: {result['prediction_vector_max']*100:.2f}%")
        print(f"   Mean confidence: {result['prediction_vector_mean']*100:.2f}%")
        print(f"   Model input size: {result['model_input_size']}x{result['model_input_size']}")
        
        # Check if this looks like it should have detected a disease
        top_name = result['top_prediction'].lower()
        if 'healthy' in top_name:
            print(f"\n🤔 ANALYSIS: Model predicts HEALTHY")
            
            # Find disease predictions
            diseases = [p for p in result['sorted_predictions'] 
                       if 'healthy' not in p['class'].lower()]
            
            if diseases:
                print(f"   But other diseases detected:")
                for d in diseases[:3]:
                    print(f"     - {d['class']}: {d['confidence']}%")
            
            # Check if it's too close to healthy
            if result['sorted_predictions'][1]['confidence'] > 10:
                print(f"\n⚠️  Close call! 2nd highest is {result['sorted_predictions'][1]['class']}")
                print(f"    at {result['sorted_predictions'][1]['confidence']}%")
        
        return True
    
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to backend at {BACKEND_URL}")
        print(f"   Make sure Flask is running: python app.py")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main entry point"""
    print("="*75)
    print("🔍 TOMATO DISEASE MODEL - PREDICTION DEBUG")
    print("="*75)
    
    # Get image path from command line or prompt
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
    else:
        # Interactive mode
        print("\n📁 Available image files in current directory:")
        images = list(Path('.').glob('*.jpg')) + list(Path('.').glob('*.png')) + list(Path('.').glob('*.jpeg'))
        
        if not images:
            print("   (No image files found)")
            image_path = input("\n📸 Enter image file path: ").strip()
        else:
            for idx, img in enumerate(images, 1):
                print(f"   {idx}. {img.name}")
            
            choice = input("\n   Select image number (or enter path): ").strip()
            try:
                idx = int(choice) - 1
                image_path = str(images[idx])
            except (ValueError, IndexError):
                image_path = choice
    
    # Test the prediction
    success = test_prediction(image_path)
    
    if success:
        print(f"\n" + "="*75)
        print("✅ TEST COMPLETE!")
        print("\n💡 INTERPRETATION GUIDE:")
        print("   - If top prediction is NOT 'Tomato_healthy' (>50%): Disease detected ✓")
        print("   - If all confidences are similar (<15%): Model may not be trained properly ✗")
        print("   - If 'Tomato_healthy' shows 100%: Model loading wrong weights ✗")
        print(f"\n📍 Backend running at: {BACKEND_URL}")
    else:
        print(f"\n" + "="*75)
        print("❌ TEST FAILED - Check the error messages above")
    
    print("="*75 + "\n")

if __name__ == "__main__":
    main()
