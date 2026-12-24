"""
Diagnostic Tool - Debug Model Predictions
==========================================
Shows exactly what the Colab model is predicting for any image
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

import tensorflow as tf
from PIL import Image
import numpy as np
from io import BytesIO
from ai.cnn_disease_model import (
    _model, _class_names, _model_input_size, load_cnn_model,
    _is_colab_model, _check_image_content
)

def analyze_raw_predictions(image_bytes: bytes):
    """Get RAW predictions from model without any filtering"""
    
    print("\n" + "="*80)
    print("DIAGNOSTIC: RAW MODEL PREDICTIONS")
    print("="*80)
    
    # Ensure model is loaded
    if _model is None:
        print("[Loading model...]")
        load_cnn_model()
    
    if _model is None:
        print("[ERROR] Model failed to load!")
        return
    
    print(f"\nModel Info:")
    print(f"  Type: {'Colab-Trained' if _is_colab_model else 'Locally-Trained'}")
    print(f"  Input size: {_model_input_size}")
    print(f"  Classes: {len(_class_names)}")
    
    # Load image
    print(f"\nImage Processing:")
    image = Image.open(BytesIO(image_bytes)).convert('RGB')
    print(f"  Original size: {image.size}")
    
    # Check content
    rejection = _check_image_content(image)
    if rejection:
        print(f"  [CONTENT CHECK] {rejection.get('error', 'Rejected')}")
        return
    print(f"  [CONTENT CHECK] ✓ Passed")
    
    # Resize
    img_resized = image.resize(_model_input_size)
    print(f"  Resized to: {_model_input_size}")
    
    # Normalize
    img_array = tf.keras.utils.img_to_array(img_resized) / 255.0
    print(f"  Normalized: min={img_array.min():.3f}, max={img_array.max():.3f}, mean={img_array.mean():.3f}")
    
    # Batch
    img_batch = tf.expand_dims(img_array, 0)
    print(f"  Batch shape: {img_batch.shape}")
    
    # Predict
    print(f"\nModel Prediction (RAW LOGITS):")
    predictions = _model.predict(img_batch, verbose=0)
    print(f"  Raw logits shape: {predictions.shape}")
    print(f"  Raw logits: {predictions[0]}")
    
    # Apply softmax
    scores = tf.nn.softmax(predictions[0]).numpy()
    print(f"\nModel Prediction (SOFTMAX SCORES):")
    print(f"  Softmax shape: {scores.shape}")
    print(f"  Sum of scores: {scores.sum():.6f}")
    
    # Sort and display
    print(f"\nAll 10 Class Predictions (sorted by confidence):")
    print("-" * 80)
    
    sorted_idx = np.argsort(scores)[::-1]
    for rank, idx in enumerate(sorted_idx, 1):
        class_name = _class_names[idx]
        confidence = scores[idx]
        bar_length = int(confidence * 40)
        bar = '█' * bar_length + '░' * (40 - bar_length)
        marker = "🔴 TOP" if rank == 1 else "    "
        print(f"  {rank:2}. {marker} [{bar}] {confidence*100:6.2f}% | {class_name}")
    
    print("-" * 80)
    
    # Analysis
    print(f"\nAnalysis:")
    top_idx = sorted_idx[0]
    top_class = _class_names[top_idx]
    top_score = scores[top_idx]
    
    print(f"  🏆 Top Prediction: {top_class}")
    print(f"  📊 Confidence: {top_score*100:.2f}%")
    
    if top_score < 0.4:
        print(f"  ⚠️  WARNING: Low confidence (< 40%)")
    elif top_score < 0.6:
        print(f"  ⚠️  CAUTION: Moderate confidence (40-60%)")
    else:
        print(f"  ✓ Good confidence (> 60%)")
    
    # Check for "healthy" anomalies
    healthy_idx = None
    for i, name in enumerate(_class_names):
        if 'healthy' in name.lower():
            healthy_idx = i
            break
    
    if healthy_idx is not None:
        healthy_score = scores[healthy_idx]
        print(f"\n  Healthy Class Score: {healthy_score*100:.2f}%")
        if healthy_score > top_score:
            print(f"  ⚠️  ALERT: Healthy score is HIGHER than top disease!")
            print(f"     This explains why you're getting 'HEALTHY' results for diseased leaves")
    
    print("\n" + "="*80)

if __name__ == "__main__":
    print("\nProvide an image file path or a URL to test")
    print("Example: python diagnose_predictions.py test_image.jpg")
    
    # For testing, create a test image
    print("\nCreating test images...")
    
    # Test 1: Green leaf (should be healthy)
    print("\n" + "="*80)
    print("TEST 1: Green Leaf (Expected: Healthy)")
    print("="*80)
    green_img = Image.new('RGB', (224, 224), color=(34, 139, 34))
    green_bytes = BytesIO()
    green_img.save(green_bytes, format='PNG')
    green_bytes.seek(0)
    analyze_raw_predictions(green_bytes.getvalue())
    
    # Test 2: Brown/diseased leaf
    print("\n" + "="*80)
    print("TEST 2: Brown Leaf (Expected: Disease)")
    print("="*80)
    brown_img = Image.new('RGB', (224, 224), color=(139, 90, 43))
    brown_bytes = BytesIO()
    brown_img.save(brown_bytes, format='PNG')
    brown_bytes.seek(0)
    analyze_raw_predictions(brown_bytes.getvalue())
