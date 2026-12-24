"""
Decision Tree — Plant Care Level Advisor
==========================================
Algorithm: Decision Tree Classifier (sklearn.tree.DecisionTreeClassifier)

Purpose:
  Given user's experience level, available time, space type, and budget,
  recommend the appropriate care difficulty tier and specific care actions.

Features:
  experience  : 0=beginner, 1=intermediate, 2=expert
  time_per_week: 0=<1hr, 1=1-3hrs, 2=3+hrs
  space_type   : 0=indoor, 1=balcony/small, 2=outdoor/garden
  budget       : 0=low(<500/mo), 1=medium, 2=high(>2000/mo)

Target:
  care_tier: 0=easy, 1=medium, 2=advanced
"""

import numpy as np
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.model_selection import cross_val_score

# ── Training data ─────────────────────────────────────────────────────────────
# [experience, time_per_week, space_type, budget] → care_tier
_X_TRAIN = np.array([
    # Easy plants (tier 0)
    [0, 0, 0, 0], [0, 0, 0, 1], [0, 1, 0, 0], [0, 0, 1, 0],
    [0, 1, 1, 0], [0, 0, 0, 2], [1, 0, 0, 0], [0, 1, 0, 1],
    # Medium plants (tier 1)
    [1, 1, 1, 1], [1, 1, 0, 1], [1, 2, 1, 0], [0, 2, 1, 1],
    [1, 0, 1, 1], [0, 2, 2, 1], [1, 1, 2, 0], [1, 2, 0, 1],
    # Advanced plants (tier 2)
    [2, 2, 2, 2], [2, 1, 2, 2], [2, 2, 1, 2], [1, 2, 2, 2],
    [2, 2, 2, 1], [2, 2, 0, 2], [1, 2, 2, 1], [2, 1, 2, 1],
], dtype=float)

_Y_TRAIN = np.array([
    0,0,0,0, 0,0,0,0,  # easy
    1,1,1,1, 1,1,1,1,  # medium
    2,2,2,2, 2,2,2,2,  # advanced
])

CARE_TIER_LABELS = {0: 'Easy', 1: 'Medium', 2: 'Advanced'}

# Plants recommended per tier
TIER_PLANTS = {
    0: ['Aloe Vera', 'Pothos', 'Succulent', 'Snake Plant', 'ZZ Plant',
        'Mint', 'Radish', 'Marigold'],
    1: ['Tomato', 'Basil', 'Lettuce', 'Spinach', 'Chili', 'Tulsi',
        'Cucumber', 'Marigold', 'Sunflower'],
    2: ['Orchid', 'Bonsai', 'Roses', 'Citrus Tree', 'Fiddle Leaf Fig',
        'Hydroponic Lettuce', 'Carnivorous Plants'],
}

TIER_CARE_GUIDE = {
    0: {
        'watering':   'Once a week or when soil is dry 2 inches deep.',
        'fertilizing': 'Once a month with balanced liquid fertilizer.',
        'pruning':    'Remove dead leaves only.',
        'tools_needed': ['Watering can', 'Basic potting soil'],
        'time_commitment': '< 1 hour/week',
    },
    1: {
        'watering':   'Every 2–3 days; check soil moisture before watering.',
        'fertilizing': 'Biweekly with NPK 10-10-10 during growing season.',
        'pruning':    'Pinch tips to encourage bushy growth. Deadhead flowers.',
        'tools_needed': ['Watering can', 'Fertilizer', 'Pruning shears', 'pH meter'],
        'time_commitment': '1–3 hours/week',
    },
    2: {
        'watering':   'Daily monitoring; drip irrigation system preferred.',
        'fertilizing': 'Weekly with specialized fertilizer based on growth stage.',
        'pruning':    'Regular shaping, grafting for some plants, pest scouting daily.',
        'tools_needed': ['Drip system', 'pH/EC meters', 'Grow lights', 'Pest traps',
                         'Specialized soil mixes'],
        'time_commitment': '3+ hours/week',
    },
}

# ── Model ─────────────────────────────────────────────────────────────────────
_dt_model = None
_cv_scores = None
_TREE_RULES = None

def _init_dt():
    global _dt_model, _cv_scores, _TREE_RULES
    if _dt_model is not None:
        return

    print("[DecisionTree] Initializing Care Advisor model...")
    _dt_model = DecisionTreeClassifier(
        max_depth=4,
        min_samples_leaf=2,
        criterion='gini',
        random_state=42,
    )
    _dt_model.fit(_X_TRAIN, _Y_TRAIN)

    # Cross-validation accuracy
    _cv_scores = cross_val_score(_dt_model, _X_TRAIN, _Y_TRAIN, cv=3, scoring='accuracy')
    
    # Export tree rules (for transparency)
    _TREE_RULES = export_text(
        _dt_model,
        feature_names=['experience', 'time_per_week', 'space_type', 'budget']
    )
    
    print(f"[DecisionTree] Care Advisor ready. CV Accuracy: {_cv_scores.mean():.2f}")


# ═════════════════════════════════════════════════════════════════════════════
def _encode_user(experience: str, time_per_week: str,
                 space_type: str, budget: str) -> np.ndarray:
    exp_map   = {'beginner': 0, 'intermediate': 1, 'expert': 2}
    time_map  = {'<1': 0, 'low': 0, '1-3': 1, 'medium': 1, '3+': 2, 'high': 2}
    space_map = {'indoor': 0, 'balcony': 1, 'terrace': 1, 'rooftop': 1,
                 'outdoor': 2, 'garden': 2}
    bud_map   = {'low': 0, 'medium': 1, 'high': 2}

    e = exp_map.get(experience.lower(), 0)
    t = time_map.get(time_per_week.lower(), 1)
    s = space_map.get(space_type.lower(), 1)
    b = bud_map.get(budget.lower(), 0)

    return np.array([[e, t, s, b]], dtype=float)


def recommend_care_level(experience: str, time_per_week: str,
                         space_type: str, budget: str) -> dict:
    """
    Uses Decision Tree to recommend an appropriate care tier.

    Args:
        experience   : 'beginner' | 'intermediate' | 'expert'
        time_per_week: '<1' | '1-3' | '3+'
        space_type   : 'indoor' | 'balcony' | 'outdoor'
        budget       : 'low' | 'medium' | 'high'

    Returns:
        Full care recommendation with suitable plants and care guide.
    """
    _init_dt()
    x    = _encode_user(experience, time_per_week, space_type, budget)
    tier = int(_dt_model.predict(x)[0])
    proba = _dt_model.predict_proba(x)[0]

    return {
        'recommended_tier':  CARE_TIER_LABELS[tier],
        'tier_index':        tier,
        'confidence':        round(float(proba[tier]) * 100, 1),
        'all_tier_probs': {
            'Easy':     round(float(proba[0]) * 100, 1),
            'Medium':   round(float(proba[1]) * 100, 1),
            'Advanced': round(float(proba[2]) * 100, 1),
        },
        'recommended_plants': TIER_PLANTS[tier],
        'care_guide':         TIER_CARE_GUIDE[tier],
        'user_inputs': {
            'experience':    experience,
            'time_per_week': time_per_week,
            'space_type':    space_type,
            'budget':        budget,
        },
        'model_used':      'Decision Tree Classifier (Scikit-learn, max_depth=4)',
        'cv_accuracy':     round(float(_cv_scores.mean()) * 100, 1),
        'decision_rules':  _TREE_RULES,
    }


def get_decision_tree_info() -> dict:
    """Returns Decision Tree model info and rules."""
    _init_dt()
    return {
        'algorithm':     'Decision Tree Classifier',
        'max_depth':     4,
        'criterion':     'gini',
        'cv_accuracy':   round(float(_cv_scores.mean()) * 100, 1),
        'cv_std':        round(float(_cv_scores.std()) * 100, 1),
        'n_leaves':      int(_dt_model.get_n_leaves()),
        'tree_rules':    _TREE_RULES,
        'feature_names': ['Experience Level', 'Time Availability',
                           'Space Type', 'Budget Level'],
        'class_names':   ['Easy', 'Medium', 'Advanced'],
    }
