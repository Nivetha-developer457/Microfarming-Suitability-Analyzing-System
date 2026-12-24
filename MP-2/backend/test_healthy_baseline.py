#!/usr/bin/env python3
"""
Test script to verify healthy tomato leaf baseline validation
Demonstrates how the system rejects non-healthy leaves and accepts truly healthy ones
"""

import os
import io
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from ai.healthy_baseline import (
    analyze_healthy_baseline,
    validate_healthy_reference,
    SAMPLE_HEALTHY_CHARACTERISTICS
)

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)

def print_analysis(analysis_result):
    """Pretty print analysis results"""
    if 'error' in analysis_result:
        print(f"❌ Error: {analysis_result['error']}")
        return
    
    print(f"\n🍅 HEALTH ANALYSIS RESULTS")
    print(f"   Status: {analysis_result['health_status']}")
    print(f"   Score: {analysis_result['health_score']}%")
    print(f"   Confidence: {analysis_result['confidence']}")
    
    print(f"\n📊 DETAILS:")
    details = analysis_result['details']
    print(f"   ✓ Green Coverage: {details['green_coverage']}%")
    print(f"   ✓ Brown Spots: {details['brown_spots']}%")
    print(f"   ✓ Yellow Spots: {details['yellow_spots']}%")
    print(f"   ✓ Total Disease: {details['total_disease_ratio']}%")
    print(f"   ✓ Color Saturation: {details['color_saturation']}")
    print(f"   ✓ Brightness: {details['brightness']}")
    print(f"   ✓ Uniformity: {details['color_uniformity']}%")
    
    print(f"\n💡 RECOMMENDATION:")
    for line in analysis_result['recommendation'].split('\n'):
        print(f"   {line}")

def test_with_sample_image():
    """Test with a sample image if available"""
    print_header("TESTING HEALTHY LEAF BASELINE VALIDATOR")
    
    print(SAMPLE_HEALTHY_CHARACTERISTICS)
    
    print_header("HOW TO TEST")
    print("""
To test with real images:

1. Place a sample tomato leaf image in: MP-2/backend/test_images/
   └─ healthy_tomato.jpg (or any .jpg/.png)

2. Run this script again:
   python test_healthy_baseline.py <path_to_image>

Example:
   python test_healthy_baseline.py test_images/healthy_tomato.jpg
   python test_healthy_baseline.py test_images/diseased_leaf.png
    """)
    
    # Check for test images directory
    test_images_dir = Path(__file__).parent / "test_images"
    if test_images_dir.exists():
        test_images = list(test_images_dir.glob("*.jpg")) + list(test_images_dir.glob("*.png"))
        if test_images:
            print_header("FOUND TEST IMAGES")
            for img_path in test_images:
                print(f"\n📸 Testing: {img_path.name}")
                print("-" * 50)
                analyze_image_file(str(img_path))
    else:
        print_header("CREATE TEST DIRECTORY")
        print(f"   📁 Create directory: {test_images_dir}")
        print(f"   📸 Add some tomato leaf images there")
        print(f"   ▶️ Run this script again")

def analyze_image_file(image_path):
    """Analyze a single image file"""
    try:
        if not os.path.exists(image_path):
            print(f"❌ File not found: {image_path}")
            return
        
        with open(image_path, 'rb') as f:
            image_bytes = f.read()
        
        # Get analysis
        analysis = analyze_healthy_baseline(image_bytes)
        print_analysis(analysis)
        
        # Get validation
        print(f"\n✓ VALIDATION RESULT:")
        validation = validate_healthy_reference(image_bytes)
        print(f"   Valid as Reference: {'✅ YES' if validation['is_valid'] else '❌ NO'}")
        print(f"   Message: {validation['message']}")
        
    except Exception as e:
        print(f"❌ Error analyzing image: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Main test function"""
    print("\n" + "🍅" * 35)
    print("TOMATO LEAF HEALTHY BASELINE VALIDATOR - TEST SCRIPT")
    print("🍅" * 35)
    
    if len(sys.argv) > 1:
        # Analyze provided image
        image_path = sys.argv[1]
        print_header(f"ANALYZING IMAGE: {image_path}")
        analyze_image_file(image_path)
    else:
        # Show help and examples
        test_with_sample_image()
    
    print("\n" + "=" * 70)
    print("✅ Test complete!")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
