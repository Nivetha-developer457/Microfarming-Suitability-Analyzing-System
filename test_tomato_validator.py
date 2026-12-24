"""Test the tomato-specific validator with lettuce image"""
import sys
sys.path.insert(0, 'd:/Nivetha/Mini Project  2/MP-2/backend')

from ai.leaf_image_validator import validate_leaf_image

print("="*60)
print("TOMATO-ONLY VALIDATOR TEST")
print("="*60)

# Test lettuce (should be REJECTED)
print("\n1. Testing lettuce.jpg (should be REJECTED):")
print("-"*40)
try:
    with open('lettuce.jpg', 'rb') as f:
        result = validate_leaf_image(f.read())
    
    print(f"  Valid: {result['valid']}")
    print(f"  Reason: {result['reason']}")
    print(f"  Message: {result['message']}")
    print(f"\n  Key Scores:")
    scores = result.get('scores', {})
    for key in ['tomato_green_ratio', 'light_green_ratio', 'disease_ratio', 'edge_density']:
        if key in scores:
            print(f"    {key}: {scores[key]}%")
    
    if result['valid']:
        print("\n  ⚠️ FAIL: Lettuce was ACCEPTED (should be rejected!)")
    else:
        print("\n  ✓ PASS: Lettuce correctly REJECTED")
        
except Exception as e:
    print(f"  Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
