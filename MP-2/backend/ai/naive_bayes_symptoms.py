"""
Naive Bayes Disease Classifier from Symptoms
=============================================
Algorithm: Multinomial Naive Bayes (sklearn.naive_bayes.MultinomialNB)

Purpose:
  Given a list of visible symptoms (text tags), estimate the probability
  of each disease category using Naive Bayes.

Feature vector:
  Binary bag-of-symptoms vector (symptom present=1, absent=0)

Training:
  Done on a hand-crafted symptom–disease knowledge base.
  In production this would use a larger annotated dataset.
"""

import numpy as np
from sklearn.naive_bayes import MultinomialNB
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.calibration import CalibratedClassifierCV

# ══════════════════════════════════════════════════════════════════════════════
# Symptom Knowledge Base  (symptom → disease mapping)
# ══════════════════════════════════════════════════════════════════════════════
SYMPTOM_DISEASE_DATA = [
    # (symptoms_list, disease_label)
    (['yellow_spots', 'brown_edges', 'wilting'],            'Fungal Blight'),
    (['black_spots', 'mold_growth', 'wet_lesions'],         'Fungal Blight'),
    (['gray_powder', 'white_coating', 'stunted_growth'],    'Powdery Mildew'),
    (['yellow_leaves', 'drooping', 'wet_soil'],             'Root Rot'),
    (['yellow_leaves', 'brown_spots', 'irregular_pattern'], 'Fungal Leaf Spot'),
    (['transparent_spots', 'water_soaked', 'dark_center'],  'Bacterial Spot'),
    (['slimy_spots', 'foul_smell', 'yellowing'],            'Bacterial Rot'),
    (['tiny_holes', 'curled_edges', 'sticky_residue'],      'Aphid Infestation'),
    (['silver_streaks', 'distorted_leaves', 'dotted_pattern'], 'Spider Mite'),
    (['mosaic_pattern', 'distorted_growth', 'color_streaks'], 'Mosaic Virus'),
    (['yellow_margins', 'leaf_curl', 'small_leaves'],       'Yellow Leaf Curl Virus'),
    (['pale_green', 'stunted', 'no_spots'],                 'Nutrient Deficiency'),
    (['purple_tint', 'slow_growth', 'dark_veins'],          'Phosphorus Deficiency'),
    (['interveinal_yellowing', 'green_veins'],              'Iron Deficiency'),
    (['green_leaves', 'normal_growth', 'firm_stem'],        'Healthy'),
    (['vibrant_color', 'no_spots', 'upright'],              'Healthy'),
    (['brown_lesions', 'concentric_rings', 'lower_leaves'], 'Fungal Blight'),
    (['stippled_appearance', 'webbing', 'bronze_color'],    'Spider Mite'),
    (['dark_cankers', 'sunken_areas', 'gumming'],           'Bacterial Canker'),
    (['wilting_despite_water', 'crown_rot', 'dark_roots'],  'Root Rot'),
]

ALL_SYMPTOMS = [
    'yellow_spots', 'brown_edges', 'wilting', 'black_spots', 'mold_growth',
    'wet_lesions', 'gray_powder', 'white_coating', 'stunted_growth',
    'yellow_leaves', 'drooping', 'wet_soil', 'brown_spots', 'irregular_pattern',
    'transparent_spots', 'water_soaked', 'dark_center', 'slimy_spots',
    'foul_smell', 'yellowing', 'tiny_holes', 'curled_edges', 'sticky_residue',
    'silver_streaks', 'distorted_leaves', 'dotted_pattern', 'mosaic_pattern',
    'distorted_growth', 'color_streaks', 'yellow_margins', 'leaf_curl',
    'small_leaves', 'pale_green', 'stunted', 'no_spots', 'purple_tint',
    'slow_growth', 'dark_veins', 'interveinal_yellowing', 'green_veins',
    'green_leaves', 'normal_growth', 'firm_stem', 'vibrant_color', 'upright',
    'brown_lesions', 'concentric_rings', 'lower_leaves', 'stippled_appearance',
    'webbing', 'bronze_color', 'dark_cankers', 'sunken_areas', 'gumming',
    'wilting_despite_water', 'crown_rot', 'dark_roots',
]

DISEASE_TREATMENTS = {
    'Fungal Blight':          'Apply Mancozeb fungicide. Remove affected leaves. Avoid overhead watering.',
    'Powdery Mildew':         'Use potassium bicarbonate spray. Improve air circulation. Apply neem oil.',
    'Root Rot':               'Reduce watering. Improve soil drainage. Apply fungicide drench (Pythium-active).',
    'Fungal Leaf Spot':       'Copper fungicide spray. Remove fallen leaves. Rotate crops.',
    'Bacterial Spot':         'Copper bactericide. Remove infected parts. Avoid leaf wetness.',
    'Bacterial Rot':          'Remove infected tissue. Apply copper. Do not compost infected material.',
    'Aphid Infestation':      'Neem oil or insecticidal soap spray. Introduce ladybugs. Hose off with water.',
    'Spider Mite':            'Neem oil + soap solution. Increase humidity. Miticide for severe cases.',
    'Mosaic Virus':           'No chemical cure. Remove infected plants. Control aphid vectors.',
    'Yellow Leaf Curl Virus': 'No cure. Remove plant. Control whitefly vectors with yellow sticky traps.',
    'Nutrient Deficiency':    'Apply balanced NPK fertilizer. Test soil pH. Add organic compost.',
    'Phosphorus Deficiency':  'Add superphosphate or bone meal. Adjust soil pH to 6.0–7.0.',
    'Iron Deficiency':        'Apply chelated iron fertilizer. Adjust soil pH below 7.5.',
    'Bacterial Canker':       'Prune infected branches. Apply copper spray. Sterilize pruning tools.',
    'Healthy':                '✅ Plant looks healthy! Maintain regular care routine.',
}

# ══════════════════════════════════════════════════════════════════════════════
# Train Naive Bayes
# ══════════════════════════════════════════════════════════════════════════════
_mlb    = MultiLabelBinarizer(classes=ALL_SYMPTOMS)
_nb_clf = None
_disease_labels = []

def _train_naive_bayes():
    global _nb_clf, _disease_labels

    X_raw = [row[0] for row in SYMPTOM_DISEASE_DATA]
    y_raw = [row[1] for row in SYMPTOM_DISEASE_DATA]

    X = _mlb.fit_transform(X_raw)   # binary feature matrix
    _disease_labels = sorted(set(y_raw))

    # MultinomialNB provides probabilities; using it directly for small dataset
    _nb_clf = MultinomialNB(alpha=1.0)
    _nb_clf.fit(X, y_raw)
    print(f"[NaiveBayes] Trained on {len(X_raw)} symptom records, "
          f"{len(set(y_raw))} disease classes.")

_train_naive_bayes()


# ══════════════════════════════════════════════════════════════════════════════
# Public API
# ══════════════════════════════════════════════════════════════════════════════
def predict_disease_from_symptoms(symptoms: list[str]) -> dict:
    """
    Given a list of observed symptoms, use Multinomial Naive Bayes to
    estimate the probability of each disease.

    Args:
        symptoms: List of symptom strings (must match ALL_SYMPTOMS keys
                  or be normalized). Unknown symptoms are ignored.

    Returns:
        {
          top_disease, top_probability, top_treatment,
          all_probabilities: [{disease, probability}],
          symptoms_used, available_symptoms
        }
    """
    if _nb_clf is None:
        return {'error': 'Naive Bayes model not trained.'}

    # Normalize and filter symptoms
    normalized = [s.strip().lower().replace(' ', '_') for s in symptoms]
    valid = [s for s in normalized if s in ALL_SYMPTOMS]

    if not valid:
        return {
            'error':              'No recognizable symptoms provided.',
            'available_symptoms': ALL_SYMPTOMS,
            'symptoms_you_sent':  symptoms,
        }

    # Encode
    x = _mlb.transform([valid])

    proba_vec = _nb_clf.predict_proba(x)[0]
    classes   = _nb_clf.classes_

    all_probs = sorted(
        [{'disease': cls, 'probability': round(float(p) * 100, 2)}
         for cls, p in zip(classes, proba_vec)],
        key=lambda d: -d['probability']
    )

    top = all_probs[0]

    return {
        'top_disease':       top['disease'],
        'top_probability':   top['probability'],
        'top_treatment':     DISEASE_TREATMENTS.get(top['disease'], 'Consult a plant specialist.'),
        'all_probabilities': all_probs,
        'symptoms_used':     valid,
        'symptoms_ignored':  [s for s in normalized if s not in ALL_SYMPTOMS],
        'available_symptoms': ALL_SYMPTOMS,
        'model_used':        'Multinomial Naive Bayes (Scikit-learn)',
    }


def get_available_symptoms() -> list:
    """Returns the full list of recognizable symptom keywords."""
    return ALL_SYMPTOMS
