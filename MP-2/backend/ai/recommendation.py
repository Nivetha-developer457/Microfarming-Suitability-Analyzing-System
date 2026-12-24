"""
Plant Recommendation - Weighted Scoring Algorithm
==================================================
Calculates a suitability score (0-100%) for each plant based on user preferences.

Weight Distribution:
  - Location / Space  : 35%  ← primary driver for space accuracy
  - Plant Preferences : 25%
  - Sunlight          : 15%
  - Water Requirement : 10%
  - Soil Type         :  7%
  - Temperature       :  5%
  - Experience Level  :  3%
"""

# ── SVM space-category → compatible location keywords ────────────────────────
# Mirrors SPACE_PLANT_CATEGORIES in svm_space_analysis.py
_SVM_CATEGORY_LOCATIONS = {
    0: ['indoor', 'windowsill', 'home', 'micro', 'container'],
    1: ['balcony', 'windowsill', 'indoor', 'container', 'potted', 'patio'],
    2: ['balcony', 'terrace', 'indoor', 'vertical', 'rooftop', 'container'],
    3: ['outdoor', 'garden', 'terrace', 'rooftop', 'balcony', 'farm', 'field'],
}

# Plants that are strictly indoor and must NOT be recommended for open/large spaces
_STRICT_INDOOR_KEYWORDS = ['indoor', 'windowsill', 'home', 'houseplant']
_STRICT_OUTDOOR_KEYWORDS = ['outdoor', 'garden', 'field', 'farm', 'large']

# ---- Temperature compatibility data ----
# Maps plant name keywords to (min_temp, max_temp) ranges in Celsius
PLANT_TEMP_RANGES = {
    'tomato': (18, 32),
    'lettuce': (7, 22),
    'spinach': (5, 20),
    'basil': (20, 35),
    'mint': (10, 28),
    'rosemary': (5, 30),
    'chili': (22, 38),
    'chili pepper': (20, 35),
    'pepper': (20, 35),
    'cucumber': (18, 32),
    'radish': (7, 22),
    'coriander': (15, 28),
    'curry leaf': (18, 35),
    'aloe': (18, 40),
    'aloe vera': (15, 35),
    'tulsi': (20, 38),
    'roses': (15, 30),
    'rose': (10, 30),
    'lavender': (10, 30),
    'sunflower': (20, 35),
    'hibiscus': (15, 35),
    'marigold': (15, 30),
    'fern': (10, 25),
    'pothos': (15, 35),
    'snake plant': (15, 30),
    'spider plant': (15, 28),
    'peace lily': (18, 30),
    'zz plant': (15, 30),
    'monstera': (18, 30),
    'jade plant': (10, 30),
    'carrot': (5, 25),
    'strawberry': (10, 25),
    'eggplant': (20, 35),
    'brinjal': (20, 35),
    'fiddle leaf fig': (18, 30),
    'cactus': (20, 45),
    'succulent': (15, 40),
}


def _get_temp_score(plant_name: str, user_temp: float | None) -> float:
    """Score 0-100 based on how well the temperature matches the plant's range."""
    if user_temp is None:
        return 70  # neutral score if no temp data

    plant_key = None
    for key in PLANT_TEMP_RANGES:
        if key in plant_name.lower():
            plant_key = key
            break

    if not plant_key:
        return 70  # unknown plant – neutral

    t_min, t_max = PLANT_TEMP_RANGES[plant_key]

    if t_min <= user_temp <= t_max:
        return 100
    elif user_temp < t_min:
        diff = t_min - user_temp
        return max(0, 100 - diff * 8)
    else:
        diff = user_temp - t_max
        return max(0, 100 - diff * 8)


def calculate_weighted_score(plant: dict, user_preferences: dict):
    """
    Calculates a suitability score for a plant based on user preferences.

    Weights:
        location   : 25%
        water      : 20%
        sunlight   : 20%
        soil       : 15%
        temperature: 15%
        experience :  5%
    """

    # ---- Define Weights ----
    weights = {
        "location":    0.35,  # primary factor — space suitability drives accuracy
        "preferences": 0.25,  # user's explicit goals (flowering, edible, etc.)
        "sunlight":    0.15,
        "water":       0.10,
        "soil":        0.07,
        "temperature": 0.05,
        "experience":  0.03,
    }

    factor_scores = {}

    # ---- 1. Location (Space Compatibility) ----
    plant_locations = plant.get('suitable_locations', [])
    if isinstance(plant_locations, str):
        plant_locations = [plant_locations]
    plant_locs_lower = [loc.lower() for loc in plant_locations]
    combined_locs = ' '.join(plant_locs_lower)

    user_location = user_preferences.get('location', '').lower()
    space_type = user_preferences.get('spaceType', '').lower()
    vertical_potential = user_preferences.get('verticalPotential', 0)

    # SVM category index (-1 means not provided)
    svm_category = int(user_preferences.get('svmSpaceCategory', -1))

    location_score = 60  # neutral default — no penalty when location info is absent

    # --- Path 1: SVM category scoring (highest precision) ---
    if svm_category >= 0:
        compat_locs = _SVM_CATEGORY_LOCATIONS.get(svm_category, [])
        # Check if the plant explicitly supports any of the SVM-compatible locations
        if any(cl in combined_locs for cl in compat_locs):
            location_score = 100
        elif plant_locs_lower:
            # Penalise strict outdoor plants in minimal/windowsill spaces
            if svm_category in (0, 1) and any(kw in combined_locs for kw in _STRICT_OUTDOOR_KEYWORDS):
                location_score = 5   # hard penalty — outdoor plant in tiny indoor space
            # Penalise strict indoor plants in premium outdoor garden
            elif svm_category == 3 and plant_locs_lower and all(
                any(kw in loc for kw in _STRICT_INDOOR_KEYWORDS) for loc in plant_locs_lower
            ):
                location_score = 15
            else:
                location_score = 40  # partial — location data incomplete or ambiguous
        else:
            location_score = 60     # no location data on plant — neutral
    else:
        # --- Path 2: Fallback to text-based matching ---
        for loc in plant_locs_lower:
            if user_location and (user_location in loc or loc in user_location):
                location_score = 100
                break
            if space_type and (space_type in loc or loc in space_type):
                location_score = 85
                break
            if vertical_potential > 0.5 and 'vertical' in loc:
                location_score = 100
                break
            outdoor_kw = ['outdoor', 'balcony', 'terrace', 'rooftop', 'garden']
            indoor_kw  = ['indoor', 'home', 'windowsill']
            if (any(k in loc for k in outdoor_kw) and
                    any(k in user_location for k in outdoor_kw)):
                location_score = 80
                break
            if (any(k in loc for k in indoor_kw) and
                    any(k in user_location for k in indoor_kw)):
                location_score = 80
                break
        # If no keyword matched at all, keep the neutral 60 (no space info = no penalty)
    factor_scores['location'] = location_score

    # ---- 2. Water ----
    # Levels: Low, Medium, High | User types: Tap, Filtered, Rainwater
    p_water = plant.get('water_requirement', '').lower()
    u_water = user_preferences.get('waterType', '').lower()

    WATER_COMPAT_MAP = {
        # (plant_need, user_supply): score
        ('low', 'tap'): 100,
        ('low', 'filtered'): 100,
        ('low', 'rainwater'): 90,
        ('medium', 'tap'): 100,
        ('medium', 'filtered'): 100,
        ('medium', 'rainwater'): 95,
        ('high', 'tap'): 80,
        ('high', 'filtered'): 90,
        ('high', 'rainwater'): 100,
    }

    water_score = WATER_COMPAT_MAP.get((p_water, u_water), 60)
    if p_water == u_water:
        water_score = 100
    factor_scores['water'] = water_score

    # ---- 3. Sunlight ----
    p_sun = plant.get('sunlight_requirement', '').lower()
    u_sun = user_preferences.get('sunlightAvailability', '').lower()

    SUN_COMPAT_MAP = {
        # (plant_need, user_availability): score
        ('full sun', 'full day'): 100,
        ('full sun', 'morning'): 60,
        ('full sun', 'afternoon'): 70,
        ('full sun', 'limited'): 20,
        ('partial shade', 'full day'): 80,
        ('partial shade', 'morning'): 100,
        ('partial shade', 'afternoon'): 95,
        ('partial shade', 'limited'): 70,
        ('full shade', 'full day'): 50,
        ('full shade', 'morning'): 70,
        ('full shade', 'afternoon'): 70,
        ('full shade', 'limited'): 100,
    }

    # Normalize
    sun_key_p = p_sun.replace('_', ' ')
    sun_key_u = u_sun.replace('_', ' ')
    sun_score = SUN_COMPAT_MAP.get((sun_key_p, sun_key_u), 50)
    factor_scores['sunlight'] = sun_score

    # ---- 4. Soil Type ----
    p_soil = plant.get('soil_type', [])
    if isinstance(p_soil, str):
        p_soil = [p_soil]

    u_soil = user_preferences.get('soilType', '')

    soil_score = 20
    if u_soil:
        if any(s.lower() == u_soil.lower() for s in p_soil):
            soil_score = 100
        elif any(u_soil.lower() in s.lower() or s.lower() in u_soil.lower() for s in p_soil):
            soil_score = 80
        else:
            soil_score = 30  # different soil – not ideal but can adapt

    factor_scores['soil'] = soil_score

    # ---- 5. Temperature ----
    # Use weather data if available
    weather_temp = user_preferences.get('weatherTemperature', None)
    if weather_temp is None:
        # Try to get from plant temperature fields
        temp_min = plant.get('temperature_min')
        temp_max = plant.get('temperature_max')
        if temp_min and temp_max:
            factor_scores['temperature'] = 75  # assume moderate compatibility
        else:
            factor_scores['temperature'] = 70
    else:
        factor_scores['temperature'] = _get_temp_score(plant.get('name', ''), float(weather_temp))

    # ---- 6. Experience Level ----
    p_care = plant.get('care_level', '').lower()
    u_exp = user_preferences.get('experienceLevel', '').lower()

    EXP_COMPAT_MAP = {
        ('easy', 'beginner'): 100,
        ('easy', 'intermediate'): 100,
        ('easy', 'expert'): 90,
        ('medium', 'beginner'): 60,
        ('medium', 'intermediate'): 100,
        ('medium', 'expert'): 100,
        ('hard', 'beginner'): 20,
        ('hard', 'intermediate'): 70,
        ('hard', 'expert'): 100,
    }

    exp_score = EXP_COMPAT_MAP.get((p_care, u_exp), 60)
    factor_scores['experience'] = exp_score

    # ---- 7. Plant Preferences (Category Match) ----
    p_benefits = plant.get('benefits', [])
    if isinstance(p_benefits, str):
        p_benefits = [b.strip() for b in p_benefits.split(',')]

    u_prefs = user_preferences.get('plantPreferences', [])
    if isinstance(u_prefs, str):
        u_prefs = [p.strip() for p in u_prefs.split(',') if p.strip()]
    u_prefs = [str(p).strip() for p in u_prefs if str(p).strip()]
    
    pref_score = 0
    matches = 0
    if not u_prefs:
        pref_score = 70  # neutral if no preferences set
    else:
        for up in u_prefs:
            if any(up.lower() in pb.lower() for pb in p_benefits):
                matches += 1
        
        if matches > 0:
            # Bonus for matching multiple preferences
            pref_score = min(100, 80 + (matches * 10))
        else:
            pref_score = 20  # penalty for not matching any chosen category
            
    factor_scores['preferences'] = pref_score
    required_preference_match = (not u_prefs) or (matches > 0)

    # ---- Final Weighted Score ----
    final_score = sum(factor_scores[k] * weights[k] for k in weights)
    final_score = round(min(100, max(0, final_score)), 1)

    return {
        "plant_id": plant.get('id'),
        "plant_name": plant.get('name', ''),
        "score": final_score,
        "is_recommended": (final_score >= 60) and required_preference_match,
        "required_preference_match": required_preference_match,
        "preference_matches": matches,
        "factor_scores": {
            "location":    round(factor_scores['location'], 1),
            "preferences": round(factor_scores['preferences'], 1),
            "water":       round(factor_scores['water'], 1),
            "sunlight":    round(factor_scores['sunlight'], 1),
            "soil":        round(factor_scores['soil'], 1),
            "temperature": round(factor_scores['temperature'], 1),
            "experience":  round(factor_scores['experience'], 1),
        },
        "weights": weights,
    }


def batch_recommend(plants: list, user_preferences: dict) -> list:
    """Score all plants and return sorted by score descending."""
    results = []
    u_prefs = user_preferences.get('plantPreferences', []) if user_preferences else []
    has_user_preferences = bool(u_prefs)

    for plant in plants:
        result = calculate_weighted_score(plant, user_preferences)
        if has_user_preferences and not result.get('required_preference_match', False):
            continue
        results.append(result)

    # Sort by score descending
    results.sort(key=lambda x: x['score'], reverse=True)
    return results
