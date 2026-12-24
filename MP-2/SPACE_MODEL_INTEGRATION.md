# Space Analysis Model Integration Guide

## Overview
This guide documents the integration of the trained Keras CNN model for space image validation, replacing the temporary pixel-based heuristic validation.

## What Changed

### 1. **Model File Placement**
- **Location:** `MP-2/backend/ai/space_analysis_model.keras`
- **Purpose:** Validates if uploaded images are valid growing spaces (rejects humans, pets, objects, close-ups)
- **Status:** ⚠️ **ACTION REQUIRED** - You need to manually copy the model file:

```bash
# Copy the model from Downloads to the backend AI folder
copy "C:\Users\HP\Downloads\space_analysis_model.keras" "d:\Nivetha\Mini Project  2\MP-2\backend\ai\space_analysis_model.keras"
```

### 2. **New Backend Module**
**File:** `backend/ai/space_image_validator.py`

**Key Functions:**
- `validate_space_image(image_bytes)` - Validates image using Keras model
- `load_space_validator_model()` - Loads the trained model
- `get_validator_info()` - Returns model metadata

**Features:**
- ✅ Uses TensorFlow/Keras for validation
- ✅ Fallback to basic heuristic if model unavailable
- ✅ Returns validation result with confidence score
- ✅ Graceful error handling

### 3. **New Backend API Endpoints**

**Added to `backend/app.py`:**

```python
# Validate space image (POST /api/ai/validate-space-image)
@app.route('/api/ai/validate-space-image', methods=['POST'])
@token_required
def validate_space_image_api(current_user):
    # Accepts: FormData with 'image' file
    # Returns: {is_valid, confidence, rejection_reason, validation_method}

# Get validator model info (GET /api/ai/space-validator-info)
@app.route('/api/ai/space-validator-info', methods=['GET'])
def space_validator_info_api():
    # Returns: {model_loaded, model_path, input_size, class_labels}
```

### 4. **Frontend Changes**

**File:** `project/src/components/ImageUpload/SpaceUpload.tsx`

**Removed:**
- ❌ `TEMP_STRICT_SPACE_ONLY_VALIDATION` flag (lines 28-29)
- ❌ `analyzeImagePixels()` function - 125+ lines of pixel-based heuristics
- ❌ Filename keyword rejection (human/pet/object/leaf/solid-color keywords)
- ❌ YCbCr skin detection logic
- ❌ Environmental color analysis (sky/plants/concrete)
- ❌ Temporary strict threshold calculations
- ❌ All temporary validation alerts and warnings

**Added:**
- ✅ `USE_MODEL_VALIDATION` flag (enabled by default)
- ✅ `validateImageWithModel(file)` - Calls backend Keras model API
- ✅ Updated UI text: "AI-Powered Validation" instead of "TEMPORARY STRICT MODE"
- ✅ Updated button text: "Analyzing Space with AI Validation..."

**File:** `project/src/lib/api.ts`

**Added:**
```typescript
async validateSpaceImage(formData: FormData) {
  const res = await this.fetchAuth(`${API_BASE_URL}/ai/validate-space-image`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) throw new Error('Space image validation failed');
  return await res.json();
}
```

## How It Works Now

### Upload Flow:
1. User selects image file
2. Image preview displayed
3. User clicks "Analyze Growing Space"
4. **NEW:** Image sent to backend `/api/ai/validate-space-image` endpoint
5. **NEW:** Keras model validates image (human/object/close-up detection)
6. If valid: Continue with space analysis (SVM suitability classification)
7. If invalid: Show rejection message with reason

### Model Validation:
```python
# Backend processes image through Keras CNN
image -> Preprocess -> Model.predict() -> [invalid_space, valid_space]
# Returns confidence score and validation result
```

### Fallback Behavior:
- If model file missing: Uses basic skin detection heuristic (lenient)
- If TensorFlow not installed: Uses fallback validation
- If validation error: Allows upload (doesn't block user)

## Installation Steps

### Step 1: Copy Model File
```bash
# Windows Command Prompt
copy "C:\Users\HP\Downloads\space_analysis_model.keras" "d:\Nivetha\Mini Project  2\MP-2\backend\ai\space_analysis_model.keras"

# Or manually copy the file using File Explorer
```

### Step 2: Verify Dependencies
Ensure TensorFlow is installed in your backend environment:
```bash
cd "d:\Nivetha\Mini Project  2\MP-2\backend"
pip install tensorflow
```

### Step 3: Test the Integration
```bash
# Start backend
cd "d:\Nivetha\Mini Project  2\MP-2\backend"
python app.py

# Check model info endpoint (should show model_loaded: true)
curl http://localhost:5000/api/ai/space-validator-info
```

### Step 4: Test Frontend
```bash
# Start frontend
cd "d:\Nivetha\Mini Project  2\MP-2\project"
npm run dev

# Navigate to Space Upload
# Try uploading:
# - Valid space image (should pass)
# - Human photo (should reject)
# - Object photo (should reject)
```

## Model Details

**Expected Model Architecture:**
- Input: RGB image (224x224 or dynamic size)
- Output: Binary classification or single sigmoid output
  - Class 0: Invalid space (human/object/close-up)
  - Class 1: Valid space
- Threshold: >50% confidence for acceptance

**Model Training:**
- You mentioned you trained this model for space analysis
- Please verify the model's input size and output format match the integration
- If your model has different classes or output format, update `space_image_validator.py` accordingly

## Validation Rules

**Model will REJECT:**
- ❌ Human faces, portraits, selfies
- ❌ Pets (dogs, cats, birds, etc.)
- ❌ Non-space objects (cars, phones, furniture, etc.)
- ❌ Leaf-only close-ups without space context
- ❌ Solid color/blank images

**Model will ACCEPT:**
- ✅ Balconies, terraces, rooftops
- ✅ Garden beds, outdoor spaces
- ✅ Indoor plant areas, rooms with growing space
- ✅ Empty spaces where plants can be grown
- ✅ Existing plant setups with visible space

## Troubleshooting

### Model Not Loading
**Error:** `Model file not found`
**Solution:** Ensure you copied the model file to the correct location

### TensorFlow Import Error
**Error:** `TensorFlow is not installed`
**Solution:** `pip install tensorflow` in backend environment

### Low Validation Confidence
**Error:** Valid spaces being rejected
**Solution:** Adjust threshold in `space_image_validator.py` (line 78-79)

### Frontend API Error
**Error:** `Space image validation failed`
**Solution:** Check backend console for Python errors, verify model loaded successfully

## Testing Checklist

- [ ] Model file copied to `backend/ai/space_analysis_model.keras`
- [ ] Backend starts without errors
- [ ] GET `/api/ai/space-validator-info` returns `model_loaded: true`
- [ ] Valid space images pass validation
- [ ] Human photos are rejected
- [ ] Frontend shows "AI-Powered Validation" message
- [ ] No mention of "TEMPORARY" or "STRICT MODE" in UI

## Files Modified

### Backend:
- ✅ `backend/ai/space_image_validator.py` (NEW)
- ✅ `backend/app.py` (added 2 endpoints, imported validator)

### Frontend:
- ✅ `project/src/components/ImageUpload/SpaceUpload.tsx` (removed 150+ lines, added model validation)
- ✅ `project/src/lib/api.ts` (added validateSpaceImage method)

### Documentation:
- ✅ `SPACE_MODEL_INTEGRATION.md` (this file)

## Next Steps

1. **Copy the model file** from Downloads to backend/ai/
2. **Test the validation** with various images
3. **Monitor model performance** - check confidence scores
4. **Adjust threshold** if needed for better accuracy
5. **Train new model** if validation accuracy is insufficient

## Model Retraining (If Needed)

If you need to retrain or update the model:
1. Train new model with more diverse dataset
2. Save as `space_analysis_model.keras`
3. Replace file in `backend/ai/`
4. Restart backend
5. Test validation accuracy

---

## Summary

✅ **Temporary pixel-based validation removed**
✅ **Keras CNN model integrated**
✅ **Clean UI without "TEMPORARY" warnings**
✅ **Fallback validation for graceful degradation**

**Status:** Integration complete, pending model file copy and testing.
