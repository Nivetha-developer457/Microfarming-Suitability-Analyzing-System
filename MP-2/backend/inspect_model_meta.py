
import joblib
import os
import numpy as np
from PIL import Image
import io

# Import the feature extraction logic from the backend
import sys
sys.path.append(r'd:\Nivetha\Mini Project  2\MP-2\backend\ai')
from disease_detection import _extract_features

MODEL_PATH = r'd:\Nivetha\Mini Project  2\MP-2\backend\ai\plant_disease_model.pkl'

def inspect_model():
    if not os.path.exists(MODEL_PATH):
        print("Model not found!")
        return
    
    data = joblib.load(MODEL_PATH)
    model = data['model']
    classes = data['class_names']
    
    print(f"Model: {type(model)}")
    print(f"Classes ({len(classes)}): {classes}")
    
    # Check if MLP or RandomForest
    if hasattr(model, 'named_steps'):
        mlp = model.named_steps['mlpclassifier']
        print(f"MLP Hidden Layers: {mlp.hidden_layer_sizes}")
        print(f"MLP Iterations: {mlp.n_iter_}")
        
inspect_model()
