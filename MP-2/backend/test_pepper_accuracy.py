
import joblib
import os
import numpy as np
from PIL import Image
import sys

# Import the feature extraction logic
sys.path.append(r'd:\Nivetha\Mini Project  2\MP-2\backend\ai')
from disease_detection import _extract_features

MODEL_PATH = r'd:\Nivetha\Mini Project  2\MP-2\backend\ai\plant_disease_model.pkl'
TEST_DIR = r'd:\Nivetha\Mini Project  2\MP-2\backend\dataset\disease_images\Pepper__bell___Bacterial_spot'

def test_model():
    if not os.path.exists(MODEL_PATH):
        print("Model not found!")
        return
    
    data = joblib.load(MODEL_PATH)
    model = data['model']
    classes = data['class_names']
    
    if not os.path.exists(TEST_DIR):
        print(f"Test dir not found: {TEST_DIR}")
        return
    
    files = [f for f in os.listdir(TEST_DIR) if f.lower().endswith(('.jpg', '.jpeg', '.png'))][:10]
    total = 0
    correct = 0
    
    print(f"Testing {len(files)} images from Pepper__bell___Bacterial_spot...")
    
    for f in files:
        img_path = os.path.join(TEST_DIR, f)
        try:
            with Image.open(img_path) as img:
                feat = _extract_features(img).reshape(1, -1)
                pred_idx = model.predict(feat)[0]
                proba = model.predict_proba(feat)[0]
                conf = np.max(proba)
                pred_label = classes[pred_idx]
                
                print(f"File: {f} | Pred: {pred_label} | Conf: {conf:.2f}")
                
                if pred_label == 'Pepper__bell___Bacterial_spot':
                    correct += 1
                total += 1
        except Exception as e:
            print(f"Error processing {f}: {e}")
            
    if total > 0:
        print(f"\nAccuracy on this sample: {correct/total*100:.2f}%")

test_model()
