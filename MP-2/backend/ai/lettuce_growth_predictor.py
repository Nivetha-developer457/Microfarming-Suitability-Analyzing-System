import logging
import math
import os
from datetime import datetime

import requests

import joblib
import numpy as np
import pandas as pd


_DIR = os.path.dirname(os.path.abspath(__file__))
_BACKEND_DIR = os.path.dirname(_DIR)
_MODEL_PATH = os.path.join(_BACKEND_DIR, 'dataset', 'lettuce_growth_model.joblib')

_artifact = None
_model = None
_feature_cols = None
_medians = None
_dataset_stats = None


SOIL_PH_DEFAULT = {
    'Loamy': 6.6,
    'Sandy': 6.2,
    'Clay': 7.1,
    'Silty': 6.8,
    'Well-drained': 6.7,
}

WATER_PH_DEFAULT = {
    'Rainwater': 6.3,
    'Filtered': 6.8,
    'Tap': 7.2,
}

WATER_TDS_DEFAULT = {
    'Rainwater': 60,
    'Filtered': 120,
    'Tap': 250,
}

CITY_HUMIDITY = {
    'chennai': 72,
    'coimbatore': 64,
    'bangalore': 58,
    'delhi': 52,
}

CITY_TEMP = {
    'chennai': 31,
    'coimbatore': 28,
    'bangalore': 25,
    'delhi': 29,
}

_DATASET_CANDIDATES = [
    os.path.join(_BACKEND_DIR, 'dataset', 'lettuce_dataset_compact.csv'),
    os.path.join(_BACKEND_DIR, 'dataset', 'lettuce_dataset_detailed.csv'),
    os.path.join(_BACKEND_DIR, 'dataset', 'lettuce_dataset_column.csv'),
]

# Agronomic realism bounds for lettuce lifecycle
LETTUCE_MIN_TOTAL_DAYS = 45.0   # full maturity minimum
LETTUCE_TYPICAL_MIN_DAYS = 45.0 # common maturity floor for full harvest
LETTUCE_MAX_TOTAL_DAYS = 85.0   # slower heading types upper bound


def _mid(low, high):
    return (low + high) / 2.0


def _safe_float(value, default=None):
    try:
        if value is None:
            return default
        if isinstance(value, str) and value.strip() == '':
            return default
        return float(value)
    except Exception:
        return default


def _norm_col(name):
    return ''.join(ch.lower() for ch in str(name) if ch.isalnum())


def _pick_col(df, aliases):
    lookup = {_norm_col(c): c for c in df.columns}
    for alias in aliases:
        key = _norm_col(alias)
        if key in lookup:
            return lookup[key]
    return None


def _load_dataset_stats():
    for path in _DATASET_CANDIDATES:
        if not os.path.exists(path):
            continue
        for enc in ('utf-8', 'cp1252', 'latin1'):
            try:
                df = pd.read_csv(path, encoding=enc)

                temp_col = _pick_col(df, ['Temperature (°C)', 'Temperature (�C)', 'Temperature'])
                humidity_col = _pick_col(df, ['Humidity (%)', 'Humidity'])
                tds_col = _pick_col(df, ['TDS Value (ppm)', 'TDS'])
                ph_col = _pick_col(df, ['pH Level', 'pH'])

                if not all([temp_col, humidity_col, tds_col, ph_col]):
                    continue

                temp = pd.to_numeric(df[temp_col], errors='coerce').dropna()
                humidity = pd.to_numeric(df[humidity_col], errors='coerce').dropna()
                tds = pd.to_numeric(df[tds_col], errors='coerce').dropna()
                ph = pd.to_numeric(df[ph_col], errors='coerce').dropna()

                if len(temp) == 0 or len(humidity) == 0 or len(tds) == 0 or len(ph) == 0:
                    continue

                return {
                    'temperature': {
                        'median': float(temp.median()),
                        'q25': float(temp.quantile(0.25)),
                        'q75': float(temp.quantile(0.75)),
                    },
                    'humidity': {
                        'median': float(humidity.median()),
                        'q25': float(humidity.quantile(0.25)),
                        'q75': float(humidity.quantile(0.75)),
                    },
                    'tds': {
                        'median': float(tds.median()),
                        'q25': float(tds.quantile(0.25)),
                        'q75': float(tds.quantile(0.75)),
                    },
                    'ph': {
                        'median': float(ph.median()),
                        'q25': float(ph.quantile(0.25)),
                        'q75': float(ph.quantile(0.75)),
                    },
                    'source': path,
                }
            except Exception:
                continue
    return None


def _dataset_value(field, band='median', fallback=0.0):
    if _dataset_stats and field in _dataset_stats:
        return float(_dataset_stats[field].get(band, _dataset_stats[field].get('median', fallback)))
    return float(fallback)


def _soil_band(soil_type):
    st = str(soil_type or '').strip().lower()
    if st == 'sandy':
        return 'q25'
    if st == 'clay':
        return 'q75'
    return 'median'


def _month_features(month):
    month = max(1, min(12, int(month)))
    return math.sin(2 * math.pi * month / 12.0), math.cos(2 * math.pi * month / 12.0)


def _clamp_lifecycle_prediction(predicted_total_days, current_age_days):
    calibrated_total = max(LETTUCE_MIN_TOTAL_DAYS, min(LETTUCE_MAX_TOTAL_DAYS, float(predicted_total_days)))
    # Ensure total days can never be less than current age
    calibrated_total = max(calibrated_total, float(current_age_days))
    return calibrated_total


def load_lettuce_model():
    global _artifact, _model, _feature_cols, _medians, _dataset_stats

    if _model is not None:
        return True

    if not os.path.exists(_MODEL_PATH):
        print(f"[LettuceGrowth] Model file not found: {_MODEL_PATH}")
        return False

    try:
        _artifact = joblib.load(_MODEL_PATH)
        _model = _artifact['model']
        _feature_cols = _artifact.get('feature_cols', [
            'Temperature (°C)', 'Humidity (%)', 'TDS Value (ppm)', 'pH Level', 'month_sin', 'month_cos'
        ])
        _medians = _artifact.get('medians', {})
        _dataset_stats = _load_dataset_stats()
        if _dataset_stats and _dataset_stats.get('source'):
            print(f"[LettuceGrowth] Dataset fallback loaded from: {_dataset_stats['source']}")
        print(f"[LettuceGrowth] Model loaded successfully from: {_MODEL_PATH}")
        return True
    except Exception as e:
        print(f"[LettuceGrowth] Failed to load model: {e}")
        return False


def predict_lettuce_growth(payload):
    if _model is None and not load_lettuce_model():
        return {'error': 'Lettuce growth model not available'}

    plant_type = str(payload.get('plantType', 'Lettuce'))
    if plant_type.lower() != 'lettuce':
        return {'error': 'This model supports Lettuce only'}

    location = str(payload.get('location', '')).strip().lower()
    sunlight_hours = _safe_float(payload.get('sunlightHours'), 6.0)
    current_age_days = max(0.0, _safe_float(payload.get('currentAgeDays'), 0.0))
    planting_month = max(1, min(12, int(_safe_float(payload.get('plantingMonth'), 1))))

    planted_date = payload.get('plantedDate')
    if planted_date:
        try:
            date_value = datetime.strptime(planted_date, '%Y-%m-%d').date()
            current_age_days = max(0.0, float((datetime.utcnow().date() - date_value).days))
        except Exception:
            # Ignore invalid date format, just use currentAgeDays as is
            pass
    # If planted_date is not provided or empty, just use currentAgeDays as is (no error)

    soil_type = payload.get('soilType', '')
    water_type = payload.get('waterType', 'Tap')

    estimated_fields = []

    temperature = _safe_float(payload.get('temperature'), None)
    humidity = _safe_float(payload.get('humidity'), None)
    ph = None
    tds = None
    if temperature is None or humidity is None:
        # Try OpenWeatherMap API for any city
        api_key = os.environ.get('OPENWEATHERMAP_API_KEY')
        if api_key:
            try:
                url = f"https://api.openweathermap.org/data/2.5/weather?q={location}&appid={api_key}&units=metric"
                resp = requests.get(url, timeout=5)
                if resp.ok:
                    data = resp.json()
                    if temperature is None:
                        temperature = data['main']['temp']
                        estimated_fields.append('temperature')
                    if humidity is None:
                        humidity = data['main']['humidity']
                        estimated_fields.append('humidity')
                else:
                    logging.warning(
                        'OpenWeather request failed with status %s; using fallback weather values',
                        resp.status_code,
                    )
            except requests.RequestException as exc:
                logging.warning('OpenWeather request failed; using fallback weather values: %s', exc)

        if temperature is None:
            temperature = CITY_TEMP.get(location, _dataset_value('temperature', 'median', 26.0))
            estimated_fields.append('temperature')
        if humidity is None:
            humidity = CITY_HUMIDITY.get(location, _dataset_value('humidity', 'median', 65.0))
            estimated_fields.append('humidity')
    else:
        if temperature is None:
            temperature = CITY_TEMP.get(location, _dataset_value('temperature', 'median', 26.0))
            estimated_fields.append('temperature')
        if humidity is None:
            humidity = CITY_HUMIDITY.get(location, _dataset_value('humidity', 'median', 65.0))
            estimated_fields.append('humidity')


    # Final fallback for all fields to avoid NoneType errors
    if temperature is None:
        temperature = CITY_TEMP.get(location, _dataset_value('temperature', 'median', 26.0))
        estimated_fields.append('temperature')
    if humidity is None:
        humidity = CITY_HUMIDITY.get(location, _dataset_value('humidity', 'median', 65.0))
        estimated_fields.append('humidity')
    if ph is None:
        if str(soil_type).strip() != '':
            ph = SOIL_PH_DEFAULT.get(str(soil_type).strip(), 6.6)
        else:
            ph = _dataset_value('ph', 'median', 6.6)
        estimated_fields.append('ph')
    if tds is None:
        if str(water_type).strip() != '':
            tds = WATER_TDS_DEFAULT.get(str(water_type).strip(), 250.0)
        else:
            tds = _dataset_value('tds', 'median', 250.0)
        estimated_fields.append('tds')

    # Clamp values to safe ranges
    temperature = max(-20.0, min(60.0, float(temperature)))
    humidity = max(0.0, min(100.0, float(humidity)))
    ph = max(0.0, min(14.0, float(ph)))
    tds = max(0.0, float(tds))

    month_sin, month_cos = _month_features(planting_month)

    raw_features = {
        'Temperature (°C)': temperature,
        'Humidity (%)': humidity,
        'TDS Value (ppm)': tds,
        'pH Level': ph,
        'month_sin': month_sin,
        'month_cos': month_cos,
        'sunlight_hours': sunlight_hours,
        'current_age_days': current_age_days,
        'planting_month': planting_month,
    }

    row = {}
    for col in _feature_cols:
        if col in raw_features:
            row[col] = raw_features[col]
        elif col in _medians:
            row[col] = _medians[col]
        else:
            row[col] = 0.0

    input_df = pd.DataFrame([row], columns=_feature_cols)
    raw_predicted_total_days = float(_model.predict(input_df)[0])
    predicted_total_days = _clamp_lifecycle_prediction(raw_predicted_total_days, current_age_days)
    remaining_days = max(0, int(round(predicted_total_days - current_age_days)))

    response = {
        'predictedTotalDays': round(predicted_total_days, 1),
        'rawPredictedTotalDays': round(raw_predicted_total_days, 1),
        'estimatedFields': estimated_fields,
        'confidenceScore': 92 if not estimated_fields else max(55, 90 - 8 * len(estimated_fields)),
        'realisticRangeDays': {
            'minimum': int(LETTUCE_MIN_TOTAL_DAYS),
            'typicalMinimum': int(LETTUCE_TYPICAL_MIN_DAYS),
            'maximum': int(LETTUCE_MAX_TOTAL_DAYS),
        },
        'inputsUsed': {
            'temperature': round(float(temperature), 2),
            'humidity': round(float(humidity), 2),
            'ph': round(float(ph), 2),
            'tds': round(float(tds), 2),
            'plantingMonth': int(planting_month),
            'currentAgeDays': float(current_age_days),
            'sunlightHours': float(sunlight_hours),
            'soilType': soil_type,
            'waterType': water_type,
        }
    }

    if estimated_fields:
        spread = int(round(2 + 1.5 * len(estimated_fields)))
        response.update({
            'mode': 'estimated',
            'remainingDaysRange': [max(0, remaining_days - spread), remaining_days + spread],
        })
    else:
        response.update({
            'mode': 'exact',
            'remainingDays': remaining_days,
        })

    return response
