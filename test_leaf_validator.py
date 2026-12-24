"""
Test script for the leaf image validator (Dataset-Specific)
============================================================
Tests that the validator:
1. Accepts valid plant leaf images (like dataset)
2. Rejects space images, sky, non-plant objects
"""
import sys
sys.path.insert(0, r'd:\Nivetha\Mini Project  2\MP-2\backend')

from ai.leaf_image_validator import validate_leaf_image

# Test with the lettuce image in the project
test_image_path = r'd:\Nivetha\Mini Project  2\lettuce.jpg'

print("="*60)
print("LEAF IMAGE VALIDATOR TEST (Dataset-Specific)")
print("="*60)

try:
    with open(test_image_path, 'rb') as f:
        image_bytes = f.read()
    
    print(f"\nTesting image: {test_image_path}")
    result = validate_leaf_image(image_bytes)
    
    print(f"\nValidation Result:")
    print(f"   Valid: {result['valid']}")
    print(f"   Reason: {result['reason']}")
    print(f"   Message: {result['message']}")
    
    print(f"\nValidation Scores:")
    for key, value in result.get('scores', {}).items():
        print(f"   {key}: {value}")
        
except FileNotFoundError:
    print(f"Test image not found: {test_image_path}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
