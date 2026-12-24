# 🔍 GOOGLE COLAB - MODEL DEBUG SCRIPT
# This script loads your trained model and shows prediction details for any image
# Run this in your Google Colab to debug why it's predicting "Healthy"

import os
import json
import numpy as np
from PIL import Image
import tensorflow as tf
from google.colab import files

# ===========================
# STEP 1: Load your trained model from Colab
# ===========================
print("📦 Loading trained model...")
model = tf.keras.models.load_model('/content/tomato_disease_model.keras')

# Define 10 tomato disease classes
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

print(f"✅ Model loaded!")
print(f"   Input shape: {model.input_shape}")
print(f"   Output shape: {model.output_shape}")
print(f"   Classes: {len(CLASS_NAMES)}")

# ===========================
# STEP 2: Upload your diseased image
# ===========================
print("\n📸 Upload your diseased leaf image...")
uploaded = files.upload()

image_path = list(uploaded.keys())[0]
print(f"✅ Uploaded: {image_path}")

# ===========================
# STEP 3: Pre-process and predict
# ===========================
print("\n🔬 Processing image...")

# Load image
img = Image.open(image_path).convert('RGB')
print(f"   Original size: {img.size}")

# Get model input size from the model
input_height = model.input_shape[1]
input_width = model.input_shape[2]
print(f"   Model expects: {input_width}x{input_height}")

# Resize to model input size
img_resized = img.resize((input_width, input_height), Image.Resampling.LANCZOS)
print(f"   Resized to: {img_resized.size}")

# Convert to array and normalize
img_array = np.array(img_resized, dtype=np.float32) / 255.0
img_batch = np.expand_dims(img_array, axis=0)

print(f"   Array shape: {img_batch.shape}")
print(f"   Min value: {img_array.min():.3f}, Max value: {img_array.max():.3f}")

# ===========================
# STEP 4: Get predictions
# ===========================
print("\n🧠 Getting predictions...")
predictions = model.predict(img_batch)
print(f"   Raw predictions shape: {predictions.shape}")

# Get top prediction
top_idx = np.argmax(predictions[0])
top_confidence = predictions[0][top_idx]
top_label = CLASS_NAMES[top_idx]

print(f"\n🏆 TOP PREDICTION:")
print(f"   Class: {top_label}")
print(f"   Confidence: {top_confidence*100:.2f}%")

# ===========================
# STEP 5: Show ALL predictions (confidence for each disease)
# ===========================
print(f"\n📊 ALL CLASS PREDICTIONS (sorted by confidence):")
print(f"{'Rank':<6} {'Class':<50} {'Confidence':<15} {'%':<10}")
print("="*85)

sorted_idx = np.argsort(predictions[0])[::-1]
for rank, idx in enumerate(sorted_idx, 1):
    label = CLASS_NAMES[idx]
    conf = predictions[0][idx]
    bar = "█" * int(conf * 50)  # Visual bar
    print(f"{rank:<6} {label:<50} {conf:<15.4f} {conf*100:>6.2f}% {bar}")

# ===========================
# STEP 6: Detailed Analysis
# ===========================
print(f"\n🔍 DETAILED ANALYSIS:")
print(f"   Prediction vector: {predictions[0]}")
print(f"   Sum of all confidences: {np.sum(predictions[0]):.4f}")
print(f"   Max - Min: {np.max(predictions[0]) - np.min(predictions[0]):.4f}")
print(f"   Mean confidence: {np.mean(predictions[0]):.4f}")

# Check if predictions are uniform (bad model)
if np.max(predictions[0]) < 0.15:
    print("\n⚠️ WARNING: All predictions are uniform (<15%)")
    print("   This suggests the model is NOT trained properly!")
    print("   Check if you're using the correct 55.7 MB trained model.")
else:
    print(f"\n✅ Model is discriminating (top prediction: {top_confidence*100:.2f}%)")

# ===========================
# STEP 7: Check for specific diseases
# ===========================
print(f"\n🔎 DISEASE DETECTION CHECK:")
for disease_idx, disease_label in enumerate(CLASS_NAMES):
    if disease_idx != np.argmax(predictions[0]):  # Skip top prediction
        disease_conf = predictions[0][disease_idx]
        if disease_conf > 0.05:  # Show if >5%
            print(f"   🦠 {disease_label}: {disease_conf*100:.2f}%")

# ===========================
# STEP 8: Save results
# ===========================
results = {
    'top_prediction': top_label,
    'top_confidence': float(top_confidence),
    'all_predictions': {CLASS_NAMES[i]: float(predictions[0][i]) for i in range(len(CLASS_NAMES))},
    'input_size': f"{input_width}x{input_height}"
}

with open('prediction_results.json', 'w') as f:
    json.dump(results, f, indent=2)

print(f"\n💾 Results saved to prediction_results.json")
print("\n" + "="*85)
print("✅ DEBUG COMPLETE!")
