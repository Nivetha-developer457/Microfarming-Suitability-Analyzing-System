"""
Test script for space image validator model
============================================
Use this to test if the model is correctly rejecting invalid images
and accepting valid space images.
"""

import sys
import os

# Add backend to path
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

from ai.space_image_validator import validate_space_image, get_validator_info, VALIDATION_THRESHOLD

def test_image(image_path):
    """Test a single image"""
    print(f"\n{'='*60}")
    print(f"Testing: {os.path.basename(image_path)}")
    print(f"{'='*60}")
    
    try:
        with open(image_path, 'rb') as f:
            image_bytes = f.read()
        
        result = validate_space_image(image_bytes)
        
        print(f"✓ Image loaded successfully")
        print(f"\nValidation Result:")
        print(f"  - Valid: {result['is_valid']}")
        print(f"  - Confidence: {result['confidence']:.2f}%")
        print(f"  - Raw Prediction: {result.get('raw_prediction', 'N/A')}")
        print(f"  - Threshold: {VALIDATION_THRESHOLD*100}%")
        print(f"  - Method: {result['validation_method']}")
        
        if not result['is_valid']:
            print(f"  - Rejection Reason: {result['rejection_reason']}")
        
        print(f"\n{'✓ PASSED' if result['is_valid'] else '✗ REJECTED'}")
        
        return result
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    print("="*60)
    print("SPACE IMAGE VALIDATOR - TEST SCRIPT")
    print("="*60)
    
    # Show model info
    info = get_validator_info()
    print("\nModel Information:")
    print(f"  - Model Loaded: {info['model_loaded']}")
    print(f"  - Model Exists: {info['model_exists']}")
    print(f"  - Model Path: {info['model_path']}")
    print(f"  - Input Size: {info['input_size']}")
    print(f"  - Validation Threshold: {info['threshold_percentage']}")
    print(f"  - TensorFlow Available: {info['tensorflow_available']}")
    
    if not info['model_loaded'] and info['model_exists']:
        print("\n⚠️ Model file exists but not loaded yet (loads on first use)")
        print("Attempting to load model now...")
        from ai.space_image_validator import load_space_validator_model
        if load_space_validator_model():
            print("✓ Model loaded successfully!")
            info = get_validator_info()
        else:
            print("✗ Model failed to load!")
            return
    elif not info['model_exists']:
        print("\n⚠️ WARNING: Model file not found!")
        print("Make sure space_analysis_model.keras is in backend/ai/ folder")
        return
    
    print("\n" + "="*60)
    print("TEST CASES")
    print("="*60)
    
    # Test with command line arguments
    if len(sys.argv) > 1:
        for image_path in sys.argv[1:]:
            if os.path.exists(image_path):
                test_image(image_path)
            else:
                print(f"\n✗ File not found: {image_path}")
    else:
        print("\nUsage: python test_space_validator.py <image1.jpg> <image2.jpg> ...")
        print("\nExample:")
        print("  python test_space_validator.py valid_space.jpg invalid_human.jpg")
        print("\nExpected behavior:")
        print("  - Valid space images (balcony/garden/room): should PASS")
        print("  - Invalid images (human/object/close-up): should be REJECTED")
        print("\nTip: If invalid images are passing, increase VALIDATION_THRESHOLD")
        print("     in ai/space_image_validator.py (currently {:.0f}%)".format(VALIDATION_THRESHOLD*100))

if __name__ == "__main__":
    main()
