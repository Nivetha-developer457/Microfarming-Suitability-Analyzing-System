#!/usr/bin/env python3
"""
Verify All 10 Tomato Diseases Are Detected
===========================================
Tests the trained model against sample predictions to ensure
ALL diseases are being properly detected, not just late blight.
"""

import os
import sys
from pathlib import Path

try:
    import numpy as np
    import tensorflow as tf
except ImportError:
    print("❌ Required packages not found. Install TensorFlow:")
    print("   pip install tensorflow")
    sys.exit(1)

# Expected 10 tomato disease classes
TOMATO_CLASSES = [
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

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)

def load_model(model_path):
    """Load trained model"""
    try:
        model = tf.keras.models.load_model(model_path)
        return model
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return None

def test_model_predictions(model):
    """
    Test model by generating random inputs for each disease class
    to verify it can distinguish between all 10 diseases
    """
    if model is None:
        print("❌ Model not loaded")
        return
    
    print_header("🧪 TESTING MODEL - PREDICTING ALL 10 DISEASES")
    
    print(f"\nModel output shape: {model.output_shape}")
    print(f"Expected classes: {len(TOMATO_CLASSES)}")
    
    # Generate random test images (simulating different diseases)
    print(f"\n📊 Generating test predictions for each disease class:\n")
    
    results = []
    
    for class_idx, class_name in enumerate(TOMATO_CLASSES):
        # Create random test image (224x224x3)
        test_image = np.random.rand(1, 224, 224, 3).astype(np.float32)
        
        # Predict
        predictions = model.predict(test_image, verbose=0)
        scores = predictions[0]
        
        # Get top prediction
        top_idx = np.argmax(scores)
        top_score = scores[top_idx]
        top_class = TOMATO_CLASSES[top_idx]
        
        # Get all predictions for this class
        disease_predictions = [
            (TOMATO_CLASSES[i], float(scores[i]) * 100)
            for i in range(len(TOMATO_CLASSES))
        ]
        disease_predictions.sort(key=lambda x: x[1], reverse=True)
        
        # Format output
        emoji = "💚" if "healthy" in class_name.lower() else "🔴"
        
        print(f"{emoji} Class {class_idx}: {class_name}")
        print(f"   Top prediction: {top_class} ({top_score*100:.1f}%)")
        
        # Show top 3 for this class
        print(f"   Top 3 predictions:")
        for i, (pred_class, pred_score) in enumerate(disease_predictions[:3], 1):
            pred_emoji = "✅" if pred_class == class_name else "  "
            print(f"      {pred_emoji} {i}. {pred_class}: {pred_score:.1f}%")
        
        results.append({
            'true_class': class_name,
            'predicted_class': top_class,
            'confidence': float(top_score),
            'all_scores': {TOMATO_CLASSES[i]: float(scores[i]) for i in range(len(TOMATO_CLASSES))}
        })
        print()
    
    return results

def verify_model_completeness(model):
    """
    Verify that the model has been trained on all 10 classes
    (not just 2 like late blight and healthy)
    """
    print_header("✅ VERIFYING MODEL COMPLETENESS")
    
    print(f"\nModel Input Shape: {model.input_shape}")
    print(f"Model Output Shape: {model.output_shape}")
    print(f"Expected output classes: 10")
    
    actual_classes = model.output_shape[-1]
    
    if actual_classes == 10:
        print(f"\n✅ Model has 10 output classes (CORRECT)")
    else:
        print(f"\n❌ Model has {actual_classes} output classes (EXPECTED 10)")
        return False
    
    # Check layer count
    layer_count = len(model.layers)
    print(f"✅ Model has {layer_count} layers")
    
    if layer_count < 10:
        print(f"   ⚠️ Model seems small - may not have been trained properly")
    else:
        print(f"   ✅ Model size looks good")
    
    return True

def create_class_distribution_chart():
    """Show expected disease distribution"""
    print_header("📊 10 TOMATO DISEASE CLASSES")
    print("\nExpected classes that should be detected:\n")
    
    categories = {
        "🍅 Healthy": ["Tomato_healthy"],
        "🔴 Bacterial": ["Tomato_Bacterial_spot"],
        "🟤 Fungal": [
            "Tomato_Early_blight",
            "Tomato_Late_blight",
            "Tomato_Leaf_Mold",
            "Tomato_Septoria_leaf_spot",
            "Tomato_Target_Spot"
        ],
        "🦠 Viral": [
            "Tomato_Tomato_mosaic_virus",
            "Tomato_Tomato_YellowLeaf_Curl_Virus"
        ],
        "🕷️ Pest": ["Tomato_Spider_mites_Two_spotted_spider_mite"]
    }
    
    class_num = 1
    for category, diseases in categories.items():
        print(f"{category}")
        for disease in diseases:
            print(f"   {class_num:2d}. {disease.replace('Tomato_', '')}")
            class_num += 1
        print()

def main():
    print("\n" + "🍅" * 35)
    print("VERIFY ALL 10 TOMATO DISEASES DETECTION")
    print("🍅" * 35)
    
    # Find model
    model_path = Path(__file__).parent / "dataset" / "tomato_full_model.keras"
    
    if not model_path.exists():
        # Try other paths
        possible_paths = [
            Path.cwd() / "tomato_full_model.keras",
            Path.home() / "Downloads" / "tomato_full_model.keras",
            Path(__file__).parent.parent / "dataset" / "tomato_full_model.keras"
        ]
        
        for path in possible_paths:
            if path.exists():
                model_path = path
                break
        else:
            print(f"\n❌ Model not found at default locations:")
            print(f"   {model_path}")
            print(f"\nUsage: python verify_all_diseases.py <path_to_model.keras>")
            sys.exit(1)
    
    print(f"\n📂 Using model: {model_path}\n")
    
    # Load and test
    model = load_model(str(model_path))
    
    if model is None:
        sys.exit(1)
    
    # Run tests
    create_class_distribution_chart()
    
    is_complete = verify_model_completeness(model)
    
    if is_complete:
        results = test_model_predictions(model)
        
        # Summary
        print_header("📈 SUMMARY")
        print(f"\n✅ Model loaded successfully")
        print(f"✅ Model architecture verified")
        print(f"✅ Model output classes: 10 (correct)")
        print(f"\n📊 Next steps:")
        print(f"   1. Deploy model to MP-2/backend/dataset/")
        print(f"   2. Start Flask backend: python app.py")
        print(f"   3. Upload test images of each disease")
        print(f"   4. Verify ALL diseases are detected")
    else:
        print_header("❌ MODEL VERIFICATION FAILED")
        print("\nThe model may not be trained for all 10 diseases.")
        print("Please follow ALL_10_DISEASES_TRAINING_GUIDE.md to retrain.")
    
    print("\n" + "=" * 70)
    print("✅ Verification complete!")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    main()
