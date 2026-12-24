import os
import numpy as np
import joblib
from PIL import Image
import sys

# Import feature extraction from the detection script
sys.path.append(os.path.join(os.path.dirname(__file__), 'ai'))
from disease_detection import _extract_features

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'ai', 'plant_disease_model.pkl')
DATASET_DIR = os.path.join(os.path.dirname(__file__), 'dataset', 'disease_images')

def verify_diseases():
    if not os.path.exists(MODEL_PATH):
        print(f"Model not found at {MODEL_PATH}")
        return

    print("Loading model...")
    model_data = joblib.load(MODEL_PATH)
    model = model_data['model']
    class_names = model_data['class_names']

    tomato_classes = [c for c in class_names if 'Tomato' in c]
    print(f"Analyzing {len(tomato_classes)} Tomato classes...")

    for target_class in tomato_classes:
        folder_path = os.path.join(DATASET_DIR, target_class)
        if not os.path.exists(folder_path):
            print(f"Skipping {target_class} - folder not found.")
            continue

        print(f"\nTesting: {target_class}")
        images = os.listdir(folder_path)[:20] # Test 20 images
        correct = 0
        confusions = {}

        for img_name in images:
            img_path = os.path.join(folder_path, img_name)
            try:
                with Image.open(img_path) as img:
                    feat = _extract_features(img).reshape(1, -1)
                    pred_idx = model.predict(feat)[0]
                    pred_label = class_names[pred_idx]
                    
                    if pred_label == target_class:
                        correct += 1
                    else:
                        confusions[pred_label] = confusions.get(pred_label, 0) + 1
            except Exception as e:
                print(f"Error processing {img_name}: {e}")

        print(f"  Accuracy: {correct}/{len(images)} ({correct/len(images)*100:.1f}%)")
        if confusions:
            print(f"  Confusions: {confusions}")

if __name__ == "__main__":
    verify_diseases()
