"""
Growth Prediction Module
========================
Algorithm: Linear Regression (sklearn.linear_model.LinearRegression)

Features:
  - AgeDays         : Plant age in days
  - GrowthRateFactor: plant-type-specific rate (encoded)
  - Temperature     : Environmental temperature (°C)
  - Humidity        : Relative Humidity (%)
  - SunlightHours   : Average daily sunlight

Target:
  - HeightCm        : Predicted plant height (cm)

Additionally exposes predict_days_to_maturity() using a separate
multi-feature regression trained on synthetic maturity data.
"""

import os
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score

# ── Paths ────────────────────────────────────────────────────────────────────
_DIR = os.path.dirname(__file__)
CSV_PATH = os.path.join(_DIR, '..', 'dataset', 'growth_data.csv')

# ── Plant reference data ──────────────────────────────────────────────────────
PLANT_META = {
    'Tomato':    {'base_days': 75,  'growth_factor': 1.5, 'max_height': 200},
    'Basil':     {'base_days': 30,  'growth_factor': 0.8, 'max_height': 60},
    'Rose':      {'base_days': 120, 'growth_factor': 1.0, 'max_height': 150},
    'Lettuce':   {'base_days': 45,  'growth_factor': 0.5, 'max_height': 30},
    'Spinach':   {'base_days': 40,  'growth_factor': 0.6, 'max_height': 35},
    'Mint':      {'base_days': 60,  'growth_factor': 0.9, 'max_height': 80},
    'Chili':     {'base_days': 90,  'growth_factor': 1.2, 'max_height': 120},
    'Cucumber':  {'base_days': 60,  'growth_factor': 1.3, 'max_height': 250},
    'Radish':    {'base_days': 25,  'growth_factor': 0.4, 'max_height': 25},
    'Coriander': {'base_days': 35,  'growth_factor': 0.5, 'max_height': 50},
    'Aloe Vera': {'base_days': 180, 'growth_factor': 0.3, 'max_height': 60},
    'Tulsi':     {'base_days': 60,  'growth_factor': 0.8, 'max_height': 70},
    'Sunflower': {'base_days': 80,  'growth_factor': 2.0, 'max_height': 300},
    'Marigold':  {'base_days': 50,  'growth_factor': 0.7, 'max_height': 60},
    'Potato':    {'base_days': 100, 'growth_factor': 1.1, 'max_height': 80},
    'Pepper':    {'base_days': 85,  'growth_factor': 0.9, 'max_height': 100},
}
DEFAULT_META = {'base_days': 70, 'growth_factor': 1.0, 'max_height': 100}

# ── Model storage ─────────────────────────────────────────────────────────────
_height_model = None          # Linear Regression: Age + GrowthFactor → Height
_maturity_model = None        # Linear Regression: Env features → Days to Maturity
_label_encoder = LabelEncoder()
_model_metrics = {}

# ═════════════════════════════════════════════════════════════════════════════
# Dataset generation
# ═════════════════════════════════════════════════════════════════════════════

def _generate_rich_dataset(n: int = 1200) -> pd.DataFrame:
    """
    Generates a synthetic dataset with 6 features for multi-variable
    Linear Regression training.
    """
    np.random.seed(42)
    plant_types = list(PLANT_META.keys())
    rows = []

    for _ in range(n):
        ptype = np.random.choice(plant_types)
        meta  = PLANT_META[ptype]

        age         = float(np.random.randint(5, 110))
        temperature = float(np.random.uniform(12, 42))
        humidity    = float(np.random.uniform(25, 95))
        sunlight    = float(np.random.uniform(2, 12))

        # Height model
        env_factor = (
            max(0.5, 1 - abs(temperature - 25) * 0.02) *
            max(0.7, 1 - abs(humidity - 60) * 0.004) *
            min(1.3, 0.8 + sunlight * 0.05)
        )
        height = min(meta['max_height'],
                     age * meta['growth_factor'] * env_factor + np.random.normal(0, 3))
        height = max(3.0, round(height, 2))

        # Days to maturity model (target variable)
        base = meta['base_days']
        temp_pen   = abs(temperature - 25) * 0.6
        humid_pen  = abs(humidity - 60) * 0.15
        sun_bonus  = (sunlight - 6) * (-1.2)
        days = round(base + temp_pen + humid_pen + sun_bonus + np.random.normal(0, 2))
        days = max(10, days)

        rows.append({
            'PlantType':        ptype,
            'AgeDays':          age,
            'GrowthRateFactor': meta['growth_factor'],
            'Temperature':      temperature,
            'Humidity':         humidity,
            'SunlightHours':    sunlight,
            'HeightCm':         height,
            'DaysToMaturity':   days,
        })

    return pd.DataFrame(rows)


# ═════════════════════════════════════════════════════════════════════════════
# Training
# ═════════════════════════════════════════════════════════════════════════════

def train_growth_model():
    """
    Trains two Linear Regression models:
      1. Height predictor   — features: AgeDays, GrowthRateFactor
      2. Maturity predictor — features: Temperature, Humidity, SunlightHours, PlantType(encoded)
    Also merges real CSV data if available.
    """
    global _height_model, _maturity_model, _label_encoder, _model_metrics

    try:
        synthetic = _generate_rich_dataset(1200)

        # Merge real CSV data if it has the original columns
        if os.path.exists(CSV_PATH):
            real = pd.read_csv(CSV_PATH)
            # Map GrowthRateFactor → Temperature/Humidity/SunlightHours defaults
            if 'Temperature' not in real.columns:
                real['Temperature']   = 25.0
                real['Humidity']      = 60.0
                real['SunlightHours'] = 6.0
                real['DaysToMaturity'] = real['AgeDays'] * 1.0  # proxy
            df = pd.concat([synthetic, real], ignore_index=True)
        else:
            df = synthetic

        # Encode plant type
        all_types = list(PLANT_META.keys()) + df['PlantType'].unique().tolist()
        _label_encoder.fit(list(set(all_types)))
        df['PlantTypeEncoded'] = df['PlantType'].apply(
            lambda p: _label_encoder.transform([p])[0]
                      if p in _label_encoder.classes_ else 0
        )

        # ── Model 1: Height Predictor (Linear Regression) ──
        X_h = df[['AgeDays', 'GrowthRateFactor', 'Temperature',
                   'Humidity', 'SunlightHours']].values
        y_h = df['HeightCm'].values

        X_h_tr, X_h_te, y_h_tr, y_h_te = train_test_split(
            X_h, y_h, test_size=0.2, random_state=42)

        _height_model = LinearRegression()
        _height_model.fit(X_h_tr, y_h_tr)
        h_pred = _height_model.predict(X_h_te)
        h_r2   = r2_score(y_h_te, h_pred)
        h_rmse = np.sqrt(mean_squared_error(y_h_te, h_pred))

        # ── Model 2: Maturity Predictor (Linear Regression) ──
        X_m = df[['Temperature', 'Humidity', 'SunlightHours',
                   'PlantTypeEncoded']].values
        y_m = df['DaysToMaturity'].values

        X_m_tr, X_m_te, y_m_tr, y_m_te = train_test_split(
            X_m, y_m, test_size=0.2, random_state=42)

        _maturity_model = LinearRegression()
        _maturity_model.fit(X_m_tr, y_m_tr)
        m_pred = _maturity_model.predict(X_m_te)
        m_r2   = r2_score(y_m_te, m_pred)
        m_rmse = np.sqrt(mean_squared_error(y_m_te, m_pred))

        _model_metrics = {
            'height_r2':   round(h_r2, 3),
            'height_rmse': round(h_rmse, 2),
            'maturity_r2': round(m_r2, 3),
            'maturity_rmse': round(m_rmse, 2),
            'training_samples': len(df),
        }

        print(f"[LinearRegression] Height Model  — R²={h_r2:.3f}, RMSE={h_rmse:.2f} cm")
        print(f"[LinearRegression] Maturity Model — R²={m_r2:.3f}, RMSE={m_rmse:.2f} days")

    except Exception as e:
        print(f"[GrowthPrediction] Training error: {e}")


# Removed top-level training


# ═════════════════════════════════════════════════════════════════════════════
# Public API
# ═════════════════════════════════════════════════════════════════════════════

def predict_growth(current_height_cm: float, age_days: float,
                   plant_type_factor: float = 1.0) -> dict:
    """
    Legacy API: predicts height 30 days from now.
    Uses Linear Regression height model.
    """
    try:
        if _height_model is not None:
            future_features = np.array([[age_days + 30, plant_type_factor, 25.0, 60.0, 6.0]])
            predicted = float(_height_model.predict(future_features)[0])
            predicted = max(current_height_cm + 1, predicted)
            return {
                'days_forward': 30,
                'predicted_height_cm': round(predicted, 2),
                'model_used': 'LinearRegression',
            }
    except Exception as e:
        print(f"[predict_growth] error: {e}")

    # Fallback
    return {
        'days_forward': 30,
        'predicted_height_cm': round(current_height_cm * 1.2, 2),
        'model_used': 'Fallback',
    }


def predict_growth_detailed(temperature: float, humidity: float,
                             sunlight_hours: float, plant_type: str) -> dict:
    """
    Detailed growth prediction using Linear Regression.

    Returns predicted days to maturity along with condition scores,
    environmental tips, and model performance metrics.
    """
    # Case-insensitive matching and simple variations
    pt_lookup = plant_type.strip().lower()
    
    # Try to find a match in PLANT_META keys
    meta = DEFAULT_META
    for key, val in PLANT_META.items():
        if key.lower() == pt_lookup or pt_lookup in key.lower():
            meta = val
            plant_type = key # Normalize name
            break

    try:
        if _maturity_model is not None and _height_model is not None:
            # Encode plant type
            if plant_type in _label_encoder.classes_:
                encoded = int(_label_encoder.transform([plant_type])[0])
            else:
                encoded = len(_label_encoder.classes_) // 2

            # Maturity prediction
            mat_features = np.array([[temperature, humidity, sunlight_hours, encoded]])
            predicted_days = float(_maturity_model.predict(mat_features)[0])
            predicted_days = max(10, round(predicted_days))

            # Height at maturity prediction (age ≈ predicted_days)
            h_features = np.array([[predicted_days, meta['growth_factor'],
                                     temperature, humidity, sunlight_hours]])
            predicted_height = float(_height_model.predict(h_features)[0])
            predicted_height = min(meta['max_height'], max(5, round(predicted_height, 1)))

            # Condition scores (0-100)
            temp_score     = max(0, round(100 - abs(temperature - 25) * 3, 1))
            humidity_score = max(0, round(100 - abs(humidity - 60) * 1.5, 1))
            sun_score      = min(100, round(sunlight_hours * 11, 1))
            overall_score  = round((temp_score + humidity_score + sun_score) / 3, 1)

            base_days     = meta['base_days']
            deviation     = predicted_days - base_days

            return {
                'plant_type':        plant_type,
                'temperature_c':     temperature,
                'humidity_pct':      humidity,
                'sunlight_hours':    sunlight_hours,
                'predicted_days':    predicted_days,
                'predicted_weeks':   round(predicted_days / 7, 1),
                'predicted_height_cm': predicted_height,
                'base_days_optimal': base_days,
                'deviation_days':    round(deviation, 0),
                'status': ('Faster than normal' if deviation < -5
                           else 'Slower than normal' if deviation > 5
                           else 'Normal'),
                'condition_scores': {
                    'temperature_score': temp_score,
                    'humidity_score':    humidity_score,
                    'sunlight_score':    sun_score,
                    'overall_score':     overall_score,
                },
                'model_used':    'LinearRegression (Scikit-learn)',
                'model_metrics': _model_metrics,
                'tips':          _growth_tips(temperature, humidity, sunlight_hours),
            }

    except Exception as e:
        print(f"[predict_growth_detailed] error: {e}")

    # Rule-based fallback
    base = meta['base_days']
    predicted_days = round(base * (1 + abs(temperature - 25) * 0.015))
    return {
        'plant_type':     plant_type,
        'predicted_days': predicted_days,
        'predicted_weeks': round(predicted_days / 7, 1),
        'base_days_optimal': base,
        'deviation_days': 0,
        'status': 'Normal',
        'condition_scores': {
            'temperature_score': 70,
            'humidity_score': 70,
            'sunlight_score': 70,
            'overall_score': 70,
        },
        'model_used': 'Rule-based Fallback',
        'model_metrics': {},
        'tips': _growth_tips(temperature, humidity, sunlight_hours),
    }


def get_model_info() -> dict:
    """Returns Linear Regression model info for the /api/model-info endpoint."""
    coefficients = {}
    if _maturity_model is not None:
        feature_names = ['Temperature', 'Humidity', 'SunlightHours', 'PlantTypeEncoded']
        coefficients = dict(zip(feature_names,
                                [round(float(c), 4) for c in _maturity_model.coef_]))
    return {
        'algorithm':    'Linear Regression',
        'library':      'scikit-learn',
        'model_status': 'trained' if _maturity_model else 'not trained',
        'metrics':      _model_metrics,
        'coefficients': coefficients,
        'intercept':    round(float(_maturity_model.intercept_), 4) if _maturity_model else None,
        'features':     ['Temperature (°C)', 'Humidity (%)',
                         'Sunlight Hours/Day', 'Plant Type (encoded)'],
        'target':       'Days to Maturity',
    }


# ─────────────────────────────────────────────────────────────────────────────
def _growth_tips(temp: float, humidity: float, sunlight: float) -> list:
    tips = []
    if temp > 35:
        tips.append("🌡️ High temperature – increase watering frequency & provide shade cloth.")
    elif temp < 15:
        tips.append("🌡️ Cool temperature – consider greenhouse or supplemental grow lights.")
    else:
        tips.append("✅ Temperature is in the optimal range (15–35°C).")

    if humidity < 40:
        tips.append("💧 Low humidity – mist plants regularly or use a humidity tray.")
    elif humidity > 80:
        tips.append("💧 High humidity – ensure good air circulation to prevent fungal diseases.")
    else:
        tips.append("✅ Humidity levels are ideal (40–80%).")

    if sunlight < 4:
        tips.append("☀️ Insufficient sunlight – add supplemental LED grow lights.")
    elif sunlight > 10:
        tips.append("☀️ Very high sunlight – ensure consistent deep watering.")
    else:
        tips.append("✅ Sunlight hours are adequate.")

    return tips
