"""
Setup script to integrate the Google Colab trained tomato disease model
This script will:
1. Copy tomato_full_model.keras to ai folder as the active CNN model
2. Create a class names JSON file for the model
"""

import os
import shutil
import json

# Paths
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BACKEND_DIR, 'dataset')
AI_DIR = os.path.join(BACKEND_DIR, 'ai')

TOMATO_MODEL_PATH = os.path.join(DATASET_DIR, 'tomato_full_model.keras')
DEST_MODEL_PATH = os.path.join(AI_DIR, 'plant_cnn_model.keras')
CLASSES_PATH = os.path.join(AI_DIR, 'plant_cnn_classes.json')

# Default tomato disease classes - Update this based on your training
TOMATO_CLASSES = [
    "Tomato_Bacterial_spot",
    "Tomato_Early_blight",
    "Tomato_Late_blight",
    "Tomato_Leaf_Mold",
    "Tomato_Septoria_leaf_spot",
    "Tomato_Spider_mites_Two_spotted_spider_mite",
    "Tomato_Target_Spot",
    "Tomato_Tomato_mosaic_virus",
    "Tomato_Tomato_YellowLeaf_Curl_Virus",
    "Tomato_healthy"
]

def setup_model():
    """Setup the trained model for the project"""
    
    print("=" * 60)
    print("TOMATO DISEASE MODEL SETUP")
    print("=" * 60)
    
    # Check if source model exists
    if not os.path.exists(TOMATO_MODEL_PATH):
        print(f"❌ ERROR: Source model not found at {TOMATO_MODEL_PATH}")
        return False
    
    # Create AI directory if it doesn't exist
    os.makedirs(AI_DIR, exist_ok=True)
    
    # Copy model to AI folder
    try:
        print(f"\n📁 Copying model...")
        print(f"   From: {TOMATO_MODEL_PATH}")
        print(f"   To:   {DEST_MODEL_PATH}")
        shutil.copy2(TOMATO_MODEL_PATH, DEST_MODEL_PATH)
        print("✅ Model copied successfully!")
    except Exception as e:
        print(f"❌ ERROR copying model: {e}")
        return False
    
    # Create or update classes JSON
    try:
        print(f"\n📝 Creating class names file...")
        with open(CLASSES_PATH, 'w') as f:
            json.dump(TOMATO_CLASSES, f, indent=2)
        print(f"✅ Classes file created: {CLASSES_PATH}")
        print(f"   Classes: {len(TOMATO_CLASSES)} disease types")
    except Exception as e:
        print(f"❌ ERROR creating classes file: {e}")
        return False
    
    print("\n" + "=" * 60)
    print("✅ SETUP COMPLETE!")
    print("=" * 60)
    print("\nThe model is now ready to use in your project.")
    print("The CNN model will be automatically loaded when the backend starts.")
    print("\nTo verify the setup:")
    print("  1. Start the Flask backend")
    print("  2. Upload a tomato leaf image to test")
    print("  3. The model should detect diseases with improved accuracy")
    print("\n" + "=" * 60)
    
    return True

if __name__ == "__main__":
    setup_model()
