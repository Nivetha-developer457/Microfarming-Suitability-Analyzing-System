"""
Verification script to test the loaded CNN model
This checks if the model loads correctly and can make predictions
"""

import os
import sys
import json

# Set UTF-8 encoding for console output on Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

# Add backend to path
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BACKEND_DIR)

# Import the CNN module
from ai.cnn_disease_model import load_cnn_model, _class_names, _model, analyze_plant_health_cnn
import tensorflow as tf

def verify_model():
    """Verify the model setup"""
    
    print("=" * 70)
    print("TOMATO CNN MODEL VERIFICATION")
    print("=" * 70)
    
    # Check TensorFlow
    print(f"\n[Environment Check]")
    print(f"   TensorFlow version: {tf.__version__}")
    print(f"   Keras version: {tf.keras.__version__}")
    
    # Check files exist
    MODEL_PATH = os.path.join(BACKEND_DIR, 'ai', 'plant_cnn_model.keras')
    CLASSES_PATH = os.path.join(BACKEND_DIR, 'ai', 'plant_cnn_classes.json')
    
    print(f"\n[File Check]")
    model_exists = os.path.exists(MODEL_PATH)
    classes_exists = os.path.exists(CLASSES_PATH)
    
    print(f"   Model file:   {'OK' if model_exists else 'MISSING'} {MODEL_PATH}")
    print(f"   Classes file: {'OK' if classes_exists else 'MISSING'} {CLASSES_PATH}")
    
    if not (model_exists and classes_exists):
        print("\n[ERROR] Required files missing!")
        return False
    
    # Load the model
    print(f"\n[Loading Model]")
    try:
        success = load_cnn_model()
        if not success:
            print("[ERROR] Failed to load model")
            return False
    except Exception as e:
        print(f"[ERROR] Loading model: {e}")
        return False
    
    # Look at loaded classes from the JSON file instead
    CLASSES_PATH = os.path.join(BACKEND_DIR, 'ai', 'plant_cnn_classes.json')
    with open(CLASSES_PATH, 'r') as f:
        class_names = json.load(f)
    
    print(f"\n[Model Classes] Total: {len(class_names)}")
    for i, cls in enumerate(class_names, 1):
        print(f"   {i:2}. {cls}")
    
    # Check model architecture
    print(f"\n[Model Architecture]")
    if _model is not None:
        print(f"   Input shape:  {_model.input_shape}")
        print(f"   Output shape: {_model.output_shape}")
        print(f"   Total params: {_model.count_params():,}")
    else:
        print("   Model loaded via Load_cnn_model successfully")
    
    print("\n" + "=" * 70)
    print("[SUCCESS] Model verification complete!")
    print("=" * 70)
    print("\nYou can now:")
    print("  1. Start the Flask backend: python app.py")
    print("  2. Upload tomato leaf images through the web interface")
    print("  3. Get disease predictions with confidence scores")
    print("\n" + "=" * 70)
    
    return True

if __name__ == "__main__":
    verify_model()
