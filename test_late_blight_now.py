#!/usr/bin/env python3
"""
Test Late Blight image directly with the model
"""
import numpy as np
import tensorflow as tf
from PIL import Image
import io
import sys

# Define classes
CLASS_NAMES = [
    'Tomato_Bacterial_spot',
    'Tomato_Early_blight',
    'Tomato_Late_blight',
    'Tomato_Leaf_Mold',
    'Tomato_Septoria_leaf_spot',
    'Tomato_Spider_mites_Two_spotted_spider_mite',
    'Tomato_Target_Spot',
    'Tomato_Tomato_mosaic_virus',
    'Tomato_Tomato_YellowLeaf_Curl_Virus',
    'Tomato_healthy'
]

print("="*80)
print("🧠 TESTING LATE BLIGHT IMAGE WITH MODEL")
print("="*80)

# Load model
model_path = "MP-2/backend/dataset/tomato_full_model.keras"
print(f"\n📦 Loading model: {model_path}")

try:
    model = tf.keras.models.load_model(model_path)
    print(f"✅ Model loaded!")
    print(f"   Input shape: {model.input_shape}")
    print(f"   Output shape: {model.output_shape}")
    print(f"   Parameters: {model.count_params():,}")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    sys.exit(1)

# Get input size
input_height = model.input_shape[1]
input_width = model.input_shape[2]

# The image data - create from the uploaded image
# For now, I'll create a test with the image you provided
print(f"\n📸 Using Late Blight image from attachment")
print(f"   Expected size: {input_width}x{input_height}")

# Since we have the image uploaded, let's create a test image
# For actual testing, you would load: Image.open('late_blight.jpg')
# But let's try to make a placeholder or use a real test

# Try to load if file exists
test_image_paths = [
    'late_blight.jpg',
    'late_blight_test.jpg', 
    'test_image.jpg'
]

pil_img = None
for path in test_image_paths:
    try:
        from pathlib import Path
        if Path(path).exists():
            pil_img = Image.open(path).convert('RGB')
            print(f"✅ Loaded from: {path}")
            break
    except:
        pass

if pil_img is None:
    print(f"⚠️  No image file found locally")
    print(f"   Create a file named 'late_blight.jpg' or 'late_blight_test.jpg'")
    sys.exit(1)

# Resize
pil_img_resized = pil_img.resize((input_width, input_height), Image.Resampling.LANCZOS)
print(f"   Original size: {pil_img.size}")
print(f"   Resized to: {pil_img_resized.size}")

# Convert to array
img_array = np.array(pil_img_resized, dtype=np.float32) / 255.0
img_batch = np.expand_dims(img_array, axis=0)

print(f"   Array shape: {img_batch.shape}")

# Predict
print(f"\n🧠 Running prediction...")
predictions = model.predict(img_batch, verbose=0)
pred_vector = predictions[0]

# Results
print(f"\n{'='*80}")
print(f"✅ PREDICTION RESULTS")
print(f"{'='*80}\n")

# Top prediction
top_idx = np.argmax(pred_vector)
top_class = CLASS_NAMES[top_idx]
top_conf = pred_vector[top_idx]

print(f"🏆 TOP PREDICTION:")
print(f"   Class: {top_class}")
print(f"   Confidence: {top_conf*100:.2f}%\n")

# All predictions sorted
print(f"📊 ALL PREDICTIONS (sorted by confidence):\n")
print(f"{'Rank':<6} {'Disease Class':<50} {'Confidence':<15}")
print(f"{'-'*80}")

sorted_idx = np.argsort(pred_vector)[::-1]
for rank, idx in enumerate(sorted_idx, 1):
    class_name = CLASS_NAMES[idx]
    conf = pred_vector[idx]
    bar = "█" * int(conf * 40)
    print(f"{rank:<6} {class_name:<50} {conf*100:>6.2f}% {bar}")

# Diagnostics
print(f"\n{'='*80}")
print(f"📈 DIAGNOSTICS")
print(f"{'='*80}\n")

print(f"Min confidence: {np.min(pred_vector)*100:.2f}%")
print(f"Max confidence: {np.max(pred_vector)*100:.2f}%")
print(f"Mean confidence: {np.mean(pred_vector)*100:.2f}%")
print(f"Variance: {np.var(pred_vector):.4f}")

# Check if this is a good prediction
if np.max(pred_vector) < 0.15:
    print(f"\n⚠️  WARNING: Low max confidence - model may not be trained!")
else:
    print(f"\n✅ Good prediction confidence")

# Check if it's Late Blight
if 'late_blight' in top_class.lower() and top_conf > 0.70:
    print(f"\n✅ LATE BLIGHT DETECTED CORRECTLY!")
elif 'late_blight' in top_class.lower():
    print(f"\n⚠️  Late Blight detected but confidence is LOW: {top_conf*100:.2f}%")
else:
    print(f"\n❌ NOT DETECTED AS LATE BLIGHT - Got: {top_class} ({top_conf*100:.2f}%)")
    
    # Find Late Blight confidence
    late_blight_idx = CLASS_NAMES.index('Tomato_Late_blight')
    late_blight_conf = pred_vector[late_blight_idx]
    print(f"   Late_blight confidence: {late_blight_conf*100:.2f}%")

print(f"\n{'='*80}\n")
