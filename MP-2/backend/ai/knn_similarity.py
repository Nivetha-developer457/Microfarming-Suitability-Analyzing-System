"""
K-Nearest Neighbors Plant Similarity Module
=============================================
Algorithm: K-Nearest Neighbors (sklearn.neighbors.KNeighborsRegressor / Classifier)

Purpose:
  1. Given a target plant, find the K most similar plants (similarity search)
  2. Given user conditions, recommend plants using KNN-based matching

Feature vector per plant:
  [water_encoded, sunlight_encoded, care_encoded, growth_rate_encoded, soil_encoded]

KNN with k=3 or k=5 finds nearest neighbors in this feature space.
"""

import numpy as np
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics.pairwise import cosine_similarity

# ── Encoding maps ─────────────────────────────────────────────────────────────
WATER_MAP = {
    'low': 0, 'minimal': 0,
    'medium': 1, 'moderate': 1, 'regular': 1,
    'high': 2, 'frequent': 2, 'daily': 2,
}
SUN_MAP = {
    'full shade': 0, 'shade': 0,
    'partial shade': 1, 'indirect': 1, 'filtered': 1,
    'partial sun': 1,
    'full sun': 2, 'direct': 2,
}
CARE_MAP = {'easy': 0, 'beginner': 0, 'medium': 1, 'moderate': 1, 'hard': 2, 'expert': 2}
GROWTH_MAP = {'slow': 0, 'medium': 1, 'moderate': 1, 'fast': 2}
SOIL_MAP = {
    'sandy': 0, 'loamy': 1, 'clay': 2, 'potting mix': 1,
    'well-drained': 1, 'moist': 2, 'any': 1,
}


def _encode_plant(plant: dict) -> np.ndarray:
    """Convert plant attributes to a numeric feature vector for KNN."""
    water   = WATER_MAP.get(str(plant.get('water_requirement', 'medium')).lower(), 1)
    sun     = SUN_MAP.get(str(plant.get('sunlight_requirement', 'partial shade')).lower(), 1)
    care    = CARE_MAP.get(str(plant.get('care_level', 'medium')).lower(), 1)
    growth  = GROWTH_MAP.get(str(plant.get('growth_rate', 'medium')).lower(), 1)

    # Soil: use first soil type if list
    raw_soil = plant.get('soil_type', ['loamy'])
    if isinstance(raw_soil, list):
        raw_soil = raw_soil[0] if raw_soil else 'loamy'
    soil = SOIL_MAP.get(str(raw_soil).lower(), 1)

    return np.array([water, sun, care, growth, soil], dtype=float)


def find_similar_plants(target_plant: dict, all_plants: list, k: int = 5) -> list:
    """
    KNN-based: Given a target plant, find k most similar plants.

    Uses cosine similarity on the feature vectors.
    Returns list of dicts: {plant, similarity_score, rank}
    """
    if len(all_plants) < 2:
        return []

    target_id  = target_plant.get('id')
    candidates = [p for p in all_plants if p.get('id') != target_id]

    if not candidates:
        return []

    # Build feature matrix
    target_vec = _encode_plant(target_plant).reshape(1, -1)
    cand_vecs  = np.array([_encode_plant(p) for p in candidates])

    # Cosine similarity (avoids scale issues)
    sims = cosine_similarity(target_vec, cand_vecs)[0]

    # Pair and sort
    ranked = sorted(
        zip(candidates, sims.tolist()),
        key=lambda x: -x[1]
    )[:k]

    return [
        {
            'plant': p,
            'similarity_score': round(s * 100, 1),
            'rank': i + 1,
            'match_reason': _match_reason(target_plant, p),
        }
        for i, (p, s) in enumerate(ranked)
    ]


def knn_recommend(user_conditions: dict, plants: list, k: int = 5) -> list:
    """
    KNN-based plant recommendation.

    Encodes user conditions as a pseudo-plant feature vector and
    finds the k nearest plants in feature space.

    user_conditions keys:
      waterType        : 'low' | 'medium' | 'high'
      sunlightAvailability: 'full shade' | 'partial shade' | 'full sun'
      experienceLevel  : 'beginner' | 'intermediate' | 'expert'
      soilType         : str
    """
    if not plants:
        return []

    # Map user conditions → feature vector
    water  = WATER_MAP.get(user_conditions.get('waterType', 'medium').lower(), 1)
    sun    = SUN_MAP.get(user_conditions.get('sunlightAvailability', 'partial shade').lower(), 1)
    care   = CARE_MAP.get(user_conditions.get('experienceLevel', 'medium').lower(), 1)
    growth = 1  # neutral
    soil   = SOIL_MAP.get(user_conditions.get('soilType', 'loamy').lower(), 1)

    user_vec   = np.array([[water, sun, care, growth, soil]], dtype=float)
    plant_vecs = np.array([_encode_plant(p) for p in plants])

    sims = cosine_similarity(user_vec, plant_vecs)[0]

    ranked = sorted(
        zip(plants, sims.tolist()),
        key=lambda x: -x[1]
    )[:k]

    return [
        {
            'plant':            p,
            'knn_score':        round(s * 100, 1),
            'rank':             i + 1,
            'algorithm':        'KNN (Cosine Similarity)',
        }
        for i, (p, s) in enumerate(ranked)
    ]


def knn_classifier_train_and_predict(plants: list, target_conditions: dict) -> list:
    """
    Trains a KNeighborsClassifier on the existing plant features and
    predicts the most suitable care category for the given conditions.

    Returns top-k predictions with confidence.
    """
    if len(plants) < 5:
        # Not enough data to train KNN
        return knn_recommend(target_conditions, plants, k=min(5, len(plants)))

    X = np.array([_encode_plant(p) for p in plants])
    y = np.array([CARE_MAP.get(p.get('care_level', 'medium').lower(), 1) for p in plants])

    # KNN Classifier (k=3)
    knn = KNeighborsClassifier(n_neighbors=min(3, len(plants)), metric='euclidean')
    knn.fit(X, y)

    # Encode user target
    water  = WATER_MAP.get(target_conditions.get('waterType', 'medium').lower(), 1)
    sun    = SUN_MAP.get(target_conditions.get('sunlightAvailability', 'partial shade').lower(), 1)
    care   = CARE_MAP.get(target_conditions.get('experienceLevel', 'medium').lower(), 1)
    soil   = SOIL_MAP.get(target_conditions.get('soilType', 'loamy').lower(), 1)
    user_X = np.array([[water, sun, care, 1, soil]])

    # Get distances and indices
    distances, indices = knn.kneighbors(user_X, n_neighbors=min(5, len(plants)))

    results = []
    for rank, (dist, idx) in enumerate(zip(distances[0], indices[0])):
        plant = plants[idx]
        score = round(max(0, 100 - dist * 20), 1)
        results.append({
            'plant':     plant,
            'knn_score': score,
            'distance':  round(float(dist), 3),
            'rank':      rank + 1,
            'algorithm': 'KNeighborsClassifier (Scikit-learn, k=3)',
        })

    return results


def _match_reason(p1: dict, p2: dict) -> str:
    """Generate a human-readable reason why two plants are similar."""
    reasons = []
    if p1.get('water_requirement') == p2.get('water_requirement'):
        reasons.append(f"same water needs ({p1.get('water_requirement')})")
    if p1.get('sunlight_requirement') == p2.get('sunlight_requirement'):
        reasons.append(f"same sunlight ({p1.get('sunlight_requirement')})")
    if p1.get('care_level') == p2.get('care_level'):
        reasons.append(f"same care level ({p1.get('care_level')})")
    if not reasons:
        reasons.append("similar growing conditions")
    return "Matches: " + ", ".join(reasons)
