# Space Validator Threshold Adjustment Guide

## Issue: Invalid Images Being Accepted

If your model correctly rejects invalid images in Colab but accepts them in production, the issue is likely the **validation threshold**.

## Understanding the Model Output

Your model uses **binary classification with sigmoid activation**:

```python
# Training code
class_mode="binary"
classes={"invalid": 0, "valid": 1}
Dense(1, activation="sigmoid")
```

**Model Output:**
- Single float value between 0.0 and 1.0
- **0.0** = 100% confident it's INVALID (human/object/close-up)
- **0.5** = Uncertain (50-50)
- **1.0** = 100% confident it's VALID (proper space)

## Current Threshold Setting

**Location:** `backend/ai/space_image_validator.py` (line 24)

```python
VALIDATION_THRESHOLD = 0.70  # 70% confidence required
```

**Current Logic:**
- If model outputs **≥ 0.70** → Accept as valid space
- If model outputs **< 0.70** → Reject as invalid

## Threshold Adjustment Guide

### If Invalid Images Are Being Accepted (Your Current Issue):

**Increase the threshold:**

```python
# More strict - require higher confidence
VALIDATION_THRESHOLD = 0.75  # 75% confidence
# OR
VALIDATION_THRESHOLD = 0.80  # 80% confidence (very strict)
# OR
VALIDATION_THRESHOLD = 0.85  # 85% confidence (extremely strict)
```

### If Valid Images Are Being Rejected:

**Decrease the threshold:**

```python
# More lenient - accept with lower confidence
VALIDATION_THRESHOLD = 0.65  # 65% confidence
# OR
VALIDATION_THRESHOLD = 0.60  # 60% confidence (lenient)
```

## Testing Procedure

### Step 1: Test Current Threshold

```bash
cd backend
python test_space_validator.py path/to/invalid_image.jpg path/to/valid_space.jpg
```

**Expected Output:**
```
Testing: invalid_image.jpg
  - Valid: False
  - Confidence: 85.0%
  - Raw Prediction: 0.1500
  - Threshold: 70.0%
✗ REJECTED

Testing: valid_space.jpg
  - Valid: True
  - Confidence: 92.0%
  - Raw Prediction: 0.9200
  - Threshold: 70.0%
✓ PASSED
```

### Step 2: Analyze Results

**Problem Scenario 1:** Invalid image shows `Valid: True`
```
Testing: human_photo.jpg
  - Valid: True  ← WRONG!
  - Raw Prediction: 0.7200  ← Just above threshold (0.70)
```
**Solution:** Increase threshold to 0.75 or 0.80

**Problem Scenario 2:** Valid space shows `Valid: False`
```
Testing: balcony.jpg
  - Valid: False  ← WRONG!
  - Raw Prediction: 0.6800  ← Just below threshold (0.70)
```
**Solution:** Decrease threshold to 0.65

### Step 3: Adjust and Retest

1. Edit `backend/ai/space_image_validator.py`
2. Change `VALIDATION_THRESHOLD = 0.70` to your new value
3. Restart backend server
4. Test again with multiple images

## Recommended Thresholds by Use Case

| Use Case | Threshold | Description |
|----------|-----------|-------------|
| **Production (Recommended)** | 0.75 | Balanced - rejects most invalid images |
| **Strict Validation** | 0.80-0.85 | Very strict - minimizes false positives |
| **Dataset Collection** | 0.65-0.70 | More lenient - allows borderline cases |
| **Testing Only** | 0.50 | Accept if model thinks it's more likely valid |

## Finding the Optimal Threshold

### Method 1: Manual Testing

Test with a variety of images:

```bash
# Invalid images (should be REJECTED)
python test_space_validator.py \
  human_selfie.jpg \
  dog_photo.jpg \
  phone_closeup.jpg \
  leaf_macro.jpg

# Valid images (should PASS)
python test_space_validator.py \
  balcony_view.jpg \
  garden_space.jpg \
  indoor_plants.jpg \
  terrace_empty.jpg
```

### Method 2: Batch Testing

Create a test script:

```python
# test_batch.py
import os
from ai.space_image_validator import validate_space_image

# Test invalid images
invalid_dir = "test_images/invalid"
for img_file in os.listdir(invalid_dir):
    img_path = os.path.join(invalid_dir, img_file)
    with open(img_path, 'rb') as f:
        result = validate_space_image(f.read())
    status = "✗ FAIL" if result['is_valid'] else "✓ PASS"
    print(f"{status} {img_file}: pred={result.get('raw_prediction', 0):.4f}")

# Test valid images
valid_dir = "test_images/valid"
for img_file in os.listdir(valid_dir):
    img_path = os.path.join(valid_dir, img_file)
    with open(img_path, 'rb') as f:
        result = validate_space_image(f.read())
    status = "✓ PASS" if result['is_valid'] else "✗ FAIL"
    print(f"{status} {img_file}: pred={result.get('raw_prediction', 0):.4f}")
```

### Method 3: Check Model Predictions

Look at the raw predictions:

```
Invalid images:
  human_selfie.jpg → 0.15 (should reject)
  dog_photo.jpg → 0.08 (should reject)
  phone_closeup.jpg → 0.72 (⚠️ TOO HIGH - increase threshold!)

Valid images:
  balcony.jpg → 0.88 (should accept)
  garden.jpg → 0.92 (should accept)
  indoor_plants.jpg → 0.68 (⚠️ TOO LOW - might need to retrain model)
```

## Quick Fixes

### Problem: Most invalid images have predictions around 0.70-0.75

**Solution:** Increase threshold to 0.80

```python
VALIDATION_THRESHOLD = 0.80  # Require 80% confidence
```

### Problem: Invalid images have predictions all over the place (0.4 to 0.9)

**Solution:** Model needs retraining with more diverse invalid examples

### Problem: Valid spaces have low predictions (0.5-0.7)

**Solution:** Either:
1. Lower threshold to 0.60-0.65, OR
2. Retrain model with more diverse valid space examples

## Debug Output

The validator now logs predictions:

```python
[Space Validator] Raw prediction: 0.7200, Valid confidence: 72.00%, Threshold: 70.0%
```

Check backend console when testing images to see these logs.

## Summary

1. **Current threshold:** 0.70 (70%)
2. **Your issue:** Invalid images being accepted
3. **Quick fix:** Increase to 0.75 or 0.80
4. **Test:** Use `test_space_validator.py` script
5. **Adjust:** Based on test results
6. **Restart:** Backend server after changes

## Files to Modify

Only one file needs editing:

```
backend/ai/space_image_validator.py
  Line 24: VALIDATION_THRESHOLD = 0.70
```

Change the value, save, restart backend, test!
