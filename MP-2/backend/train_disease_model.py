import os
import numpy as np
from PIL import Image
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
import joblib

# Configuration
DATASET_DIR = os.path.join(os.path.dirname(__file__), 'dataset', 'disease_images')
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'ai', 'plant_disease_model.pkl')
IMG_SIZE = (128, 128)

# ── Feature extraction ─────────────────────────────────────────────────────
# Using HSV color space and 8x8 grid for better spatial detail
_GRID = 8
_HBINS = 16   # Hue bins
_SBINS = 8    # Saturation bins
_VBINS = 8    # Value bins
_LBINS = 10   # LBP histogram bins
_GBINS = 8    # gradient magnitude bins

def _lbp_block(gray_block: np.ndarray) -> np.ndarray:
    """Simple P=8, R=1 LBP histogram for a single block."""
    h, w = gray_block.shape
    if h < 3 or w < 3: return np.zeros(_LBINS)
    g = gray_block.astype(np.float32)
    neighbours = [(-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1)]
    center = g[1:-1, 1:-1]
    code = np.zeros_like(center, dtype=np.uint8)
    for bit, (dr, dc) in enumerate(neighbours):
        neighbour = g[1 + dr:h - 1 + dr, 1 + dc:w - 1 + dc]
        code |= ((neighbour >= center).astype(np.uint8) << bit)
    hist, _ = np.histogram(code.ravel(), bins=_LBINS, range=(0, 256))
    return hist / (hist.sum() + 1e-7)

def extract_features(pil_img: Image.Image) -> np.ndarray:
    """Enhanced 128x128 feature extraction (HSV + LBP + Fixed Gradients)."""
    # 1. Prepare image
    img_rgb = pil_img.resize(IMG_SIZE).convert('RGB')
    img_hsv = np.array(img_rgb.convert('HSV'), dtype=np.float32)
    gray = np.array(img_rgb.convert('L'), dtype=np.float32)
    
    h, w = gray.shape
    bh, bw = h // _GRID, w // _GRID

    # 2. Global Sobel Gradient (Fixed range 0-255)
    gy = np.gradient(gray, axis=0)
    gx = np.gradient(gray, axis=1)
    grad_mag = np.sqrt(gx**2 + gy**2)

    feats = []
    for r in range(_GRID):
        for c in range(_GRID):
            rb, cb = r * bh, c * bw
            block_hsv  = img_hsv[rb:rb + bh, cb:cb + bw]
            block_gray = gray[rb:rb + bh, cb:cb + bw]
            block_grad = grad_mag[rb:rb + bh, cb:cb + bw]

            # A. HSV Histograms (Hue:16, Sat:8, Val:8)
            h_hist, _ = np.histogram(block_hsv[:,:,0], bins=_HBINS, range=(0, 256))
            s_hist, _ = np.histogram(block_hsv[:,:,1], bins=_SBINS, range=(0, 256))
            v_hist, _ = np.histogram(block_hsv[:,:,2], bins=_VBINS, range=(0, 256))
            feats.append(h_hist / (h_hist.sum() + 1e-7))
            feats.append(s_hist / (s_hist.sum() + 1e-7))
            feats.append(v_hist / (v_hist.sum() + 1e-7))

            # B. LBP texture
            feats.append(_lbp_block(block_gray))

            # C. Fixed-range Gradient histogram (0-255)
            g_hist, _ = np.histogram(block_grad.ravel(), bins=_GBINS, range=(0, 256))
            feats.append(g_hist / (g_hist.sum() + 1e-7))

    return np.concatenate(feats)

def load_data():
    """
    Loads images from the dataset directory.
    Assumes each subdirectory in DATASET_DIR is a class (label).
    """
    images = []
    labels = []
    class_names = []

    print(f"Scanning for images in {DATASET_DIR}...")
    
    if not os.path.exists(DATASET_DIR):
        print("Dataset directory not found!")
        return None, None, None

    # Get valid class folders (ignore hidden files or 'PlantVillage' folder if it's just a container)
    # We'll treat every folder with images as a class
    for folder_name in os.listdir(DATASET_DIR):
        folder_path = os.path.join(DATASET_DIR, folder_name)
        
        # Skip if not a directory
        if not os.path.isdir(folder_path):
            continue
            
        # Optional: Skip the "PlantVillage" nesting folder if it exists and is empty/redundant
        if folder_name == "PlantVillage":
            continue

        print(f"Processing class: {folder_name}")
        class_names.append(folder_name)
        class_idx = len(class_names) - 1
        
        # Limit number of images per class for memory / speed balance.
        # Increased to 2000 for better MLP accuracy.
        params_count = 0
        img_files = os.listdir(folder_path)
        for img_name in img_files:
            if params_count >= 2000:
                break
                
            img_path = os.path.join(folder_path, img_name)
            
            try:
                # Open and extract spatial colour histogram features
                with Image.open(img_path) as img:
                    feat = extract_features(img)
                    images.append(feat)
                    labels.append(class_idx)
                    params_count += 1
            except Exception as e:
                pass # Skip bad images

    return np.array(images), np.array(labels), class_names

def train_model():
    X, y, class_names = load_data()
    
    if X is None or len(X) == 0:
        print("No images found to train on.")
        return

    print(f"Loaded {len(X)} images from {len(class_names)} classes.")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Train MLP Classifier - Deeper architecture to better separate similar diseases
    # (e.g. Tomato Septoria vs Late Blight which share similar visual features)
    print("Training MLP Classifier with deeper architecture (this may take several minutes)...")
    clf = make_pipeline(
        StandardScaler(),
        MLPClassifier(
            hidden_layer_sizes=(1024, 512, 256),  # Deeper network
            max_iter=500,                          # More training iterations
            random_state=42,
            early_stopping=True,
            validation_fraction=0.1,
            n_iter_no_change=20,                  # Patience for early stopping
            learning_rate='adaptive',
            alpha=0.001                            # L2 regularization
        )
    )
    clf.fit(X_train, y_train)
    
    # Evaluate
    y_pred = clf.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"Model Training Complete. Overall Accuracy: {acc * 100:.2f}%")
    
    # Per-class accuracy for Tomato diseases
    print("\nPer-class accuracy breakdown (Tomato diseases):")
    for i, cls in enumerate(class_names):
        if 'Tomato' in cls:
            mask = y_test == i
            if mask.sum() > 0:
                cls_acc = accuracy_score(y_test[mask], y_pred[mask])
                print(f"  {cls}: {cls_acc*100:.1f}%")

    
    # Save Model and Class Names
    model_data = {
        "model": clf,
        "class_names": class_names
    }
    joblib.dump(model_data, MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")

if __name__ == "__main__":
    train_model()
