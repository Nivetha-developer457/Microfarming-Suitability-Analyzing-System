#!/usr/bin/env python3
"""
🧠 DIRECT MODEL TEST - Test the .keras file directly
This script loads your model file and tests it WITHOUT using the Flask backend.
Perfect for debugging if the model file is corrupted or wrong.

Usage:
    python test_model_directly.py path/to/tomato_full_model.keras image.jpg
"""

import sys
import json
from pathlib import Path

try:
    import numpy as np
    from PIL import Image
    import tensorflow as tf
except ImportError as e:
    print(f"❌ Missing dependency: {e}")
    print("   Install with: pip install tensorflow pillow numpy")
    sys.exit(1)

def load_model_and_test(model_path, image_path):
    """Load model and test on image"""
    
    model_path = Path(model_path)
    image_path = Path(image_path)
    
    # Verify files exist
    if not model_path.exists():
        print(f"❌ Model file not found: {model_path}")
        return False
    
    if not image_path.exists():
        print(f"❌ Image file not found: {image_path}")
        return False
    
    print(f"\n📦 Model: {model_path.name}")
    print(f"   Size: {model_path.stat().st_size / 1024 / 1024:.2f} MB")
    print(f"\n📸 Image: {image_path.name}")
    print(f"   Size: {image_path.stat().st_size / 1024:.1f} KB")
    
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
    
    try:
        # Load model
        print(f"\n🔄 Loading model...")
        model = tf.keras.models.load_model(str(model_path))
        print(f"✅ Model loaded!")
        
        # Check model properties
        print(f"\n   Input shape: {model.input_shape}")
        print(f"   Output shape: {model.output_shape}")
        print(f"   Total parameters: {model.count_params():,}")
        
        # Get input size
        input_height = model.input_shape[1]
        input_width = model.input_shape[2]
        
        # Load image
        print(f"\n🖼️  Loading image...")
        pil_img = Image.open(image_path).convert('RGB')
        print(f"   Original size: {pil_img.size}")
        
        # Resize
        pil_img_resized = pil_img.resize((input_width, input_height), Image.Resampling.LANCZOS)
        print(f"   Resized to: {input_width}x{input_height}")
        
        # Convert to array
        img_array = np.array(pil_img_resized, dtype=np.float32) / 255.0
        img_batch = np.expand_dims(img_array, axis=0)
        
        print(f"   Array shape: {img_batch.shape}")
        print(f"   Min value: {img_array.min():.3f}, Max value: {img_array.max():.3f}")
        
        # Predict
        print(f"\n🧠 Running prediction...")
        predictions = model.predict(img_batch, verbose=0)
        pred_vector = predictions[0]
        
        # Results
        print(f"✅ Prediction complete!\n")
        
        # Top prediction
        top_idx = np.argmax(pred_vector)
        top_class = CLASS_NAMES[top_idx]
        top_conf = pred_vector[top_idx]
        
        print(f"🏆 TOP PREDICTION:")
        print(f"   Class: {top_class}")
        print(f"   Confidence: {top_conf*100:.2f}%")
        
        # All predictions
        print(f"\n📊 ALL PREDICTIONS (sorted):")
        print(f"{'Rank':<6} {'Disease':<50} {'Confidence':<15}")
        print("="*75)
        
        sorted_idx = np.argsort(pred_vector)[::-1]
        for rank, idx in enumerate(sorted_idx, 1):
            class_name = CLASS_NAMES[idx]
            conf = pred_vector[idx]
            bar = "█" * int(conf * 50)
            print(f"{rank:<6} {class_name:<50} {conf*100:>6.2f}% {bar}")
        
        # Diagnostics
        print(f"\n📈 DIAGNOSTICS:")
        print(f"   Min: {np.min(pred_vector)*100:.2f}%")
        print(f"   Max: {np.max(pred_vector)*100:.2f}%")
        print(f"   Mean: {np.mean(pred_vector)*100:.2f}%")
        print(f"   Sum: {np.sum(pred_vector)*100:.2f}%")
        
        # Check for model issues
        print(f"\n🔍 MODEL STATUS:")
        
        if np.max(pred_vector) < 0.15:
            print(f"   ⚠️  ALL PREDICTIONS LOW (<15%)")
            print(f"      This suggests UNTRAINED MODEL or RANDOM WEIGHTS")
            return False
        
        if np.max(pred_vector) > 0.95:
            print(f"   ✅ CONFIDENT PREDICTIONS (>95%)")
            print(f"      Model seems well-trained")
        else:
            print(f"   ✓ Normal prediction confidence")
        
        # Check distribution
        variance = np.var(pred_vector)
        print(f"   Variance: {variance:.4f}")
        
        if variance < 0.001:
            print(f"   ⚠️  Very low variance - predictions might be uniform")
        else:
            print(f"   ✓ Good variance - model is discriminating")
        
        return True
    
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main entry"""
    print("="*75)
    print("🧠 DIRECT MODEL TEST - Load .keras file locally")
    print("="*75)
    
    # Get arguments
    if len(sys.argv) < 2:
        print("\n📋 Usage:")
        print("   python test_model_directly.py <model_path> <image_path>")
        print("\n📝 Example:")
        print("   python test_model_directly.py MP-2/backend/dataset/tomato_full_model.keras septoria.jpg")
        
        # Try to find model automatically
        model_path = Path("MP-2/backend/dataset/tomato_full_model.keras")
        if model_path.exists():
            print(f"\n✓ Found model at: {model_path}")
            image_path = input("📸 Enter image path: ").strip()
            
            success = load_model_and_test(str(model_path), image_path)
        else:
            print(f"\n❌ Cannot find model at {model_path}")
            print("   Please provide full paths")
        
        return
    
    if len(sys.argv) < 3:
        print("\n❌ Missing image path")
        print("   Usage: python test_model_directly.py <model_path> <image_path>")
        return
    
    model_path = sys.argv[1]
    image_path = sys.argv[2]
    
    success = load_model_and_test(model_path, image_path)
    
    print(f"\n" + "="*75)
    if success:
        print("✅ MODEL TEST COMPLETE")
        print("\n💡 Interpretation:")
        print("   - If top prediction is NOT 'Tomato_healthy': Disease detected ✓")
        print("   - If max confidence <15%: Wrong model file ✗")
        print("   - If max confidence >80%: Model is trained properly ✓")
    else:
        print("❌ MODEL TEST FAILED")
    print("="*75 + "\n")

if __name__ == "__main__":
    main()
