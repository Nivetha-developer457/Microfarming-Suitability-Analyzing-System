"""
Plant Disease Detection Module
================================
Algorithm: Random Forest Classifier
         (sklearn.ensemble.RandomForestClassifier)

Input:  Plant leaf image (any format, converted internally to 64×64 RGB)
Output: Health status, detected disease, confidence score, treatment plan

The model was pre-trained on PlantVillage dataset images via train_disease_model.py.
If the .pkl file is not found, a detailed fallback analysis is used based on
color frequency analysis of the image (HSV color space).
"""

import os
import io
import re
import numpy as np
from PIL import Image
import joblib

# ── Feature extraction (Sync with train_disease_model.py) ──────────────
# Using HSV color space and 8x8 grid for better spatial detail
_GRID = 8
_HBINS = 16   # Hue bins
_SBINS = 8    # Saturation bins
_VBINS = 8    # Value bins
_LBINS = 10   # LBP histogram bins
_GBINS = 8    # gradient magnitude bins
IMG_SIZE = (128, 128)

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

def _extract_features(pil_img: Image.Image) -> np.ndarray:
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

# ── Model Path ────────────────────────────────────────────────────────────────
_DIR        = os.path.dirname(__file__)
MODEL_PATH  = os.path.join(_DIR, 'plant_disease_model.pkl')

# Minimum confidence below which we consider the image unsupported / out-of-distribution
# After removing the imbalanced 'Invalid' class, we rely on this threshold.
_MIN_CONFIDENCE = 0.40


def _extract_plant_name(class_label: str) -> str:
    """
    Dynamically extract the plant name from any PlantVillage-style class label.
    Handles triple, double, and single underscore separator conventions.

    Examples:
      'Tomato_Early_blight'           -> 'Tomato'
      'Tomato__Target_Spot'           -> 'Tomato'
      'Potato___Early_blight'         -> 'Potato'
      'Pepper__bell___Bacterial_spot' -> 'Pepper Bell'
      'Apple___Apple_scab'            -> 'Apple'
      'Corn___Common_rust'            -> 'Corn'
      'Grape___Black_rot'             -> 'Grape'
    """
    # Split on the longest separator present so we isolate the plant-name segment
    if '___' in class_label:
        plant_part = class_label.split('___')[0]
    elif '__' in class_label:
        plant_part = class_label.split('__')[0]
    else:
        plant_part = class_label.split('_')[0]
    # Collapse remaining underscores to spaces and title-case
    return ' '.join(plant_part.replace('_', ' ').split()).title()


# ── Load pre-trained AI Model ────────────────────────────────────────────────
model_data = None
try:
    if os.path.exists(MODEL_PATH):
        model_data = joblib.load(MODEL_PATH)
        print(f"[AI Model] Disease model loaded — "
              f"{len(model_data.get('class_names', []))} classes.")
    else:
        print("[AI Model] No .pkl found. Color-based fallback active.")
except Exception as e:
    print(f"[AI Model] Load error: {e}")


# ═════════════════════════════════════════════════════════════════════════════
# Treatment database
# ═════════════════════════════════════════════════════════════════════════════
TREATMENTS = {
    'bacterial': {
        'treatment':  (
            "1. Apply copper-based bactericide (Bordeaux mixture) every 7 days.\n"
            "2. Remove and destroy all infected leaves immediately.\n"
            "3. Avoid overhead irrigation; water at soil level.\n"
            "4. Improve air circulation by pruning dense foliage."
        ),
        'prevention': (
            "Plant disease-resistant varieties. Rotate crops every season. "
            "Sterilize tools between plants. Avoid working with wet plants."
        ),
        'post_care': "Continue copper spray for 3–4 weeks. Monitor new growth weekly.",
        'urgency':   7,
    },
    'fungal': {
        'treatment': (
            "1. Apply a broad-spectrum fungicide (e.g., Mancozeb or Chlorothalonil).\n"
            "2. Remove severely affected leaves; bag and dispose of them.\n"
            "3. Ensure proper spacing for airflow.\n"
            "4. Avoid wetting foliage when watering."
        ),
        'prevention': (
            "Apply preventive fungicide before rainy season. "
            "Mulch around plants to prevent soil splash. "
            "Avoid high humidity by improving drainage."
        ),
        'post_care': "Reapply fungicide every 10–14 days. Rotate fungicide classes to prevent resistance.",
        'urgency':   10,
    },
    'viral': {
        'treatment': (
            "1. No chemical cure exists for viral infections.\n"
            "2. Remove and destroy infected plants immediately.\n"
            "3. Control insect vectors (aphids, whiteflies) using insecticide.\n"
            "4. Quarantine area to prevent spread."
        ),
        'prevention': (
            "Use virus-resistant cultivars. Control aphid and whitefly populations. "
            "Eliminate weeds that may harbor viruses."
        ),
        'post_care': "Monitor remaining plants daily for 2 weeks. Test new plants before introducing.",
        'urgency':   2,
    },
    'mite': {
        'treatment': (
            "1. Spray neem oil solution (2% neem oil + soap) every 5 days.\n"
            "2. Use miticides (Abamectin or Bifenazate) for severe infestations.\n"
            "3. Rinse undersides of leaves with water to dislodge mites.\n"
            "4. Increase humidity — mites thrive in dry conditions."
        ),
        'prevention': (
            "Inspect plants regularly. Introduce predatory mites (Phytoseiidae). "
            "Keep nearby weeds cleared. Avoid water stress."
        ),
        'post_care': "Re-inspect every 3 days. Treat again if mites reappear.",
        'urgency':   5,
    },
    'healthy': {
        'treatment':  "✅ Plant appears healthy! No treatment needed.",
        'prevention': (
            "Continue regular care: water at soil level, fertilize monthly, "
            "inspect leaves weekly for early signs of disease."
        ),
        'post_care': "Routine care & monitoring.",
        'urgency':   30,
    },
    'unknown': {
        'treatment':  "Isolate the plant. Monitor closely for 7 days before taking action.",
        'prevention': "Review watering habits, soil drainage, and sunlight levels.",
        'post_care':  "Consult a local nursery or agronomist if symptoms worsen.",
        'urgency':    14,
    },
}


def _disease_category(name: str) -> str:
    n = name.lower()
    if 'healthy' in n:            return 'healthy'
    if any(k in n for k in ['bacterial', 'spot']): return 'bacterial'
    if any(k in n for k in ['blight', 'mold', 'rust', 'scab', 'mildew',
                             'septoria', 'target', 'gray', 'black']):  return 'fungal'
    if any(k in n for k in ['virus', 'mosaic', 'yellow', 'curl']):    return 'viral'
    if any(k in n for k in ['mite', 'spider', 'aphid', 'insect']):    return 'mite'
    return 'unknown'


def _severity_label(days: int) -> str:
    if days <= 3:  return 'Critical'
    if days <= 7:  return 'High'
    if days <= 14: return 'Medium'
    return 'Low'


# ═════════════════════════════════════════════════════════════════════════════
# Fallback: Color-based analysis (when RF model not available)
# ═════════════════════════════════════════════════════════════════════════════
def _color_based_analysis(image: Image.Image) -> dict:
    """
    Rule-based plant health check using HSV color ratios.
    Acts as fallback when the Random Forest model is not loaded.
    """
    img = image.convert('RGB').resize((128, 128))
    arr = np.array(img, dtype=np.float32) / 255.0

    r, g, b = arr[:,:,0], arr[:,:,1], arr[:,:,2]

    # Green dominance → health indicator
    green_ratio  = float(np.mean(g > 0.35) * np.mean(g > r) * np.mean(g > b))
    yellow_ratio = float(np.mean((r > 0.55) & (g > 0.55) & (b < 0.35)))
    brown_ratio  = float(np.mean((r > 0.4) & (g < 0.3) & (b < 0.2)))
    dark_ratio   = float(np.mean((r < 0.2) & (g < 0.2) & (b < 0.2)))

    total = green_ratio + yellow_ratio + brown_ratio + dark_ratio + 1e-6
    g_pct  = green_ratio  / total
    y_pct  = yellow_ratio / total
    br_pct = brown_ratio  / total

    if g_pct > 0.45:
        disease, status, confidence = 'Healthy', 'Healthy', min(0.95, 0.72 + g_pct * 0.4)
    elif y_pct > 0.30:
        disease, status, confidence = 'Nutrient Deficiency (Yellowing)', 'Diseased', min(0.88, 0.60 + y_pct)
        if br_pct > 0.15:
            disease = 'Fungal Blight (Yellow-Brown Lesions)'
    elif br_pct > 0.25:
        disease, status, confidence = 'Fungal Infection (Brown Spots)', 'Diseased', min(0.85, 0.58 + br_pct)
    elif dark_ratio > 0.3:
        disease, status, confidence = 'Sooty Mold (Dark Coating)', 'Diseased', 0.72
    else:
        disease, status, confidence = 'Possible Stress / Unclear', 'Unknown', 0.45

    cat = _disease_category(disease)
    info = TREATMENTS.get(cat, TREATMENTS['unknown'])

    return {
        'healthStatus':           status,
        'diseaseDetected':        disease,
        'diseaseType':            cat.capitalize(),
        'confidenceScore':        round(confidence * 100, 1),
        'treatmentRecommendation': info['treatment'],
        'preventionTips':         info['prevention'],
        'postTreatmentCare':      info['post_care'],
        'daysWithoutTreatment':   info['urgency'],
        'severityLevel':          _severity_label(info['urgency']),
        'modelUsed':              'Color-Analysis Fallback (RF model not loaded)',
        'colorAnalysis': {
            'greenRatio':  round(g_pct * 100, 1),
            'yellowRatio': round(y_pct * 100, 1),
            'brownRatio':  round(br_pct * 100, 1),
        },
    }


# ═════════════════════════════════════════════════════════════════════════════
# Main: AI Inference
# ═════════════════════════════════════════════════════════════════════════════
def analyze_plant_health(image_bytes: bytes, user_plant_name: str | None = None) -> dict | None:
    """
    Analyzes a plant leaf image using trained AI Classifier (MLP).

    Steps:
      1. Load and resize image to 128x128 RGB
      2. Extract 3200 features (HSV + LBP + Gradient)
      3. Predict class + probability vector
      4. Map class label to disease category and treatment
      5. Filter by user_plant_name if provided to increase accuracy.

    Falls back to color-based analysis if model is unavailable.
    """
    try:
        image = Image.open(io.BytesIO(image_bytes)).convert('RGB')

        if model_data:
            # ── AI Model inference ───────────────────────────────────────────
            arr = _extract_features(image).reshape(1, -1)

            model       = model_data['model']
            class_names = model_data['class_names']

            pred_idx    = int(model.predict(arr)[0])
            proba       = model.predict_proba(arr)[0]
            confidence  = float(np.max(proba))

            detected = class_names[pred_idx]

            # Determine which dataset plant this prediction belongs to
            plant_name = _extract_plant_name(detected)

            # --- User-Assisted Filtering ---
            # If the user specified a plant name, we check if the top prediction matches.
            # If not, we look through the top probabilities to find the most likely match 
            # for that specific plant species.
            if user_plant_name and user_plant_name.lower() != 'not sure':
                user_label = user_plant_name.lower().strip()
                
                # Check if the primary prediction matches the user's input
                if user_label not in plant_name.lower():
                    # Look for the best match in top classes belonging to the user's specified plant
                    best_match_idx = -1
                    best_match_conf = -1.0
                    
                    for i, p in enumerate(proba):
                        cls_plant = _extract_plant_name(class_names[i]).lower()
                        if user_label in cls_plant and p > best_match_conf:
                            best_match_conf = float(p)
                            best_match_idx = i
                    
                    # If we found a valid match for the user's plant in the top probabilities, use it
                    # (Threshold of 5% to avoid completely random matches)
                    if best_match_idx != -1 and best_match_conf > 0.05:
                        pred_idx = best_match_idx
                        confidence = best_match_conf
                        detected = class_names[pred_idx]
                        plant_name = _extract_plant_name(detected)
            
            # Low confidence means the image is out-of-distribution (not a dataset plant)
            if confidence < _MIN_CONFIDENCE:
                return {
                    'healthStatus':            'Unsupported Plant',
                    'diseaseDetected':         'Plant not in dataset',
                    'plantName':               None,
                    'diseaseType':             'N/A',
                    'confidenceScore':         round(confidence * 100, 1),
                    'treatmentRecommendation': (
                        'This plant was not recognised by the detection model. '
                        'Please upload a clear leaf or stem image of a plant from the supported dataset.'
                    ),
                    'preventionTips':          'Only plants present in the training dataset can be analysed.',
                    'postTreatmentCare':       '',
                    'daysWithoutTreatment':    0,
                    'severityLevel':           'N/A',
                    'modelUsed':               'Neural Network (MLP) Classifier',
                }

            status      = 'Healthy' if 'healthy' in detected.lower() else 'Diseased'
            display     = detected.replace('___', ' — ').replace('_', ' ')
            cat         = _disease_category(detected)
            info        = TREATMENTS.get(cat, TREATMENTS['unknown'])

            # Top-5 class probabilities (explainability)
            top5 = sorted(
                [{'class': class_names[i].replace('___', ' — ').replace('_', ' '),
                  'probability': round(float(p) * 100, 2)}
                 for i, p in enumerate(proba)],
                key=lambda x: -x['probability']
            )[:5]

            return {
                'healthStatus':            status,
                'diseaseDetected':         display,
                'plantName':               plant_name,
                'diseaseType':             cat.capitalize(),
                'confidenceScore':         round(confidence * 100, 1),
                'treatmentRecommendation': info['treatment'],
                'preventionTips':          info['prevention'],
                'postTreatmentCare':       info['post_care'],
                'daysWithoutTreatment':    info['urgency'],
                'severityLevel':           _severity_label(info['urgency']),
                'modelUsed':               'Neural Network (MLP) Classifier',
                'allClassProbabilities':   top5,
            }

        else:
            # ── Color-based fallback ─────────────────────────────────────────
            return _color_based_analysis(image)

    except Exception as e:
        print(f"[analyze_plant_health] Error: {e}")
        return None
