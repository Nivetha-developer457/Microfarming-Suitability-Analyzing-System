import os
import sys
import joblib
import numpy as np
from PIL import Image

# Add the ai dir to the path so we can import disease_detection
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'ai'))
from disease_detection import _extract_features

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'ai', 'plant_disease_model.pkl')
DATASET_DIR = os.path.join(os.path.dirname(__file__), 'dataset', 'disease_images')

print("Loading model...")
model_data = joblib.load(MODEL_PATH)
model = model_data['model']
class_names = model_data['class_names']

print("Classes in model:")
for i, c in enumerate(class_names):
    print(f"  [{i}] {c}")

# --- Test Septoria specifically ---
septoria_dir = os.path.join(DATASET_DIR, 'Tomato_Septoria_leaf_spot')
late_blight_dir = os.path.join(DATASET_DIR, 'Tomato_Late_blight')

for class_dir, label in [(septoria_dir, 'Septoria'), (late_blight_dir, 'Late_Blight')]:
    print(f"\n--- Testing 10 {label} images ---")
    files = [f for f in os.listdir(class_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))][:10]
    for fname in files:
        img_path = os.path.join(class_dir, fname)
        try:
            with Image.open(img_path) as img:
                feat = _extract_features(img).reshape(1, -1)
                pred_idx = model.predict(feat)[0]
                proba = model.predict_proba(feat)[0]
                top3_idx = proba.argsort()[::-1][:3]
                top3 = [(class_names[i], round(proba[i]*100, 1)) for i in top3_idx]
                status = "OK" if class_names[pred_idx] == os.path.basename(class_dir) else "WRONG"
                print(f"  [{status}] {fname[:30]:30s} -> {class_names[pred_idx]} ({proba[pred_idx]*100:.1f}%)")
                print(f"         Top3: {top3}")
        except Exception as e:
            print(f"  Error: {fname} - {e}")
