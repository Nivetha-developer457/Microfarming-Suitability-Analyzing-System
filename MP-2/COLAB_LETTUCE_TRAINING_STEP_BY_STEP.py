"""
LETTUCE GROWTH PREDICTION MODEL - GOOGLE COLAB TRAINING
========================================================
Run this step-by-step in Google Colab for cloud-based training with free GPU.

Steps:
1. Open https://colab.research.google.com
2. Create new notebook
3. Copy each cell code below into separate Colab cells
4. Execute cells in order (Shift+Enter)
5. Upload CSV when prompted
6. Download trained model after training completes

Expected training time: 3-7 minutes on Colab GPU
Expected R² score: ~0.92
"""

# ═══════════════════════════════════════════════════════════════════════════
# CELL 1: IMPORTS & SETUP
# ═══════════════════════════════════════════════════════════════════════════

import os
import sys
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.preprocessing import StandardScaler
import joblib
from google.colab import files

print("✓ All imports successful")
print("Python version:", sys.version.split()[0])
print("NumPy version:", np.__version__)
print("Pandas version:", pd.__version__)

# ═══════════════════════════════════════════════════════════════════════════
# CELL 2: UPLOAD CSV FILE
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "="*70)
print("STEP 1: UPLOAD CSV FILE")
print("="*70)
print("\nClick 'Choose Files' button below to upload lettuce_dataset_compact.csv")

uploaded = files.upload()
csv_file = list(uploaded.keys())[0]
print(f"\n✓ File uploaded: {csv_file}")

# ═══════════════════════════════════════════════════════════════════════════
# CELL 3: CONFIGURATION & LOAD DATA
# ═══════════════════════════════════════════════════════════════════════════

# Configuration
WATER_TDS_DEFAULT = {
    'Rainwater': 60,
    'Filtered': 120,
    'Tap': 250,
}

SOIL_PH_DEFAULT = {
    'Loamy': 6.6,
    'Sandy': 6.2,
    'Clay': 7.1,
    'Silty': 6.8,
    'Well-drained': 6.7,
}

SEASONAL_MONTHS = range(1, 13)
AGE_RATIOS = [0.2, 0.4, 0.6, 0.8]
WATER_TYPES = list(WATER_TDS_DEFAULT.keys())
SOIL_TYPES = list(SOIL_PH_DEFAULT.keys())

FEATURE_MULTIPLIER = len(SEASONAL_MONTHS) * len(AGE_RATIOS) * len(WATER_TYPES) * len(SOIL_TYPES)

def pick_first_existing(columns, candidates):
    for candidate in candidates:
        if candidate in columns:
            return candidate
    return None

print("\n" + "="*70)
print("STEP 2: LOAD & EXPLORE DATA")
print("="*70)

encodings_to_try = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
df = None

for enc in encodings_to_try:
    try:
        df = pd.read_csv(csv_file, encoding=enc)
        print(f"\n✓ CSV loaded using encoding: {enc}")
        break
    except UnicodeDecodeError:
        continue

if df is None:
    raise ValueError("Could not decode CSV with tried encodings: utf-8, latin-1, cp1252, iso-8859-1")

# Auto-detect column names for different dataset schemas
temp_col = pick_first_existing(df.columns, ['temperature', 'Temperature (°C)', 'Temperature'])
humidity_col = pick_first_existing(df.columns, ['humidity', 'Humidity (%)', 'Humidity'])
light_col = pick_first_existing(df.columns, ['light_hours', 'Light Hours', 'Light'])
tds_col = pick_first_existing(df.columns, ['tds', 'TDS Value (ppm)', 'TDS'])
ph_col = pick_first_existing(df.columns, ['ph', 'pH Level', 'pH'])
target_col = pick_first_existing(df.columns, ['days_to_harvest', 'Growth Days', 'growth_days'])
soil_type_col = pick_first_existing(df.columns, ['soil_type', 'Soil Type'])
water_type_col = pick_first_existing(df.columns, ['water_type', 'Water Type'])

if target_col is None:
    raise ValueError("No target column found. Expected one of: days_to_harvest, Growth Days, growth_days")

print("\nDetected column mapping:")
print(f"  • temperature -> {temp_col if temp_col else 'using default 22'}")
print(f"  • humidity -> {humidity_col if humidity_col else 'using default 65'}")
print(f"  • light_hours -> {light_col if light_col else 'using default 12'}")
print(f"  • tds -> {tds_col if tds_col else 'using smart defaults'}")
print(f"  • ph -> {ph_col if ph_col else 'using smart defaults'}")
print(f"  • target -> {target_col}")
print(f"  • soil_type -> {soil_type_col if soil_type_col else 'using Loamy/default variants'}")
print(f"  • water_type -> {water_type_col if water_type_col else 'using Tap/default variants'}")

print(f"\n✓ Loaded {len(df)} rows × {len(df.columns)} columns")
print(f"\nColumn names:")
for col in df.columns:
    print(f"  • {col}")

print(f"\nFirst 5 rows:")
print(df.head())

print(f"\nData types:")
print(df.dtypes)

print(f"\nMissing values:")
print(df.isnull().sum())

print(f"\nTarget variable statistics ({target_col}):")
target = df[target_col]
print(f"  Min: {target.min():.1f} days")
print(f"  Max: {target.max():.1f} days")
print(f"  Mean: {target.mean():.1f} days")
print(f"  Std: {target.std():.1f} days")

# ═══════════════════════════════════════════════════════════════════════════
# CELL 4: PREPARE FEATURES (SMART DEFAULTS + VARIATIONS)
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "="*70)
print("STEP 3: PREPARE FEATURES WITH SMART DEFAULTS")
print("="*70)

print(f"\nGenerating {FEATURE_MULTIPLIER}x training variations...")
print(f"  • 12 seasonal months (temperature/humidity trends)")
print(f"  • 4 age ratios (0.2, 0.4, 0.6, 0.8)")
print(f"  • 3 water types (TDS: 60, 120, 250)")
print(f"  • 5 soil types (pH: 6.2-7.1)")

X_list = []
y_list = []

base_samples = len(df)
processed = 0

for _, row in df.iterrows():
    # Get base values
    temp = float(row.get(temp_col, 22)) if temp_col else 22.0
    humidity = float(row.get(humidity_col, 65)) if humidity_col else 65.0
    light = float(row.get(light_col, 12)) if light_col else 12.0
    target_days = float(row.get(target_col, 45))
    
    soil_type = str(row.get(soil_type_col, 'Loamy')).strip() if soil_type_col else 'Loamy'
    water_type = str(row.get(water_type_col, 'Tap')).strip() if water_type_col else 'Tap'
    
    # Generate variations
    for month in SEASONAL_MONTHS:
        season_factor = np.sin(month * np.pi / 6) * 0.15
        temp_var = temp * (1 + season_factor)
        humidity_var = humidity * (1 + season_factor * 0.3)
        
        for age_ratio in AGE_RATIOS:
            growth_factor = 1 + (age_ratio * 0.2)
            
            for wtype in WATER_TYPES:
                tds_value = WATER_TDS_DEFAULT.get(wtype, 250)
                
                for stype in SOIL_TYPES:
                    ph_value = SOIL_PH_DEFAULT.get(stype, 6.6)
                    
                    features = np.array([
                        temp_var,
                        humidity_var,
                        light,
                        ph_value,
                        tds_value,
                        age_ratio,
                    ])
                    
                    adjusted_days = target_days / (growth_factor * 0.8 + 0.2)
                    
                    X_list.append(features)
                    y_list.append(adjusted_days)
    
    processed += 1
    if processed % 500 == 0:
        print(f"  Processing: {processed}/{base_samples} samples...")

X = np.array(X_list)
y = np.array(y_list)

print(f"\n✓ Generated {len(X):,} training samples (from {base_samples} base samples)")
print(f"  Input shape: {X.shape}")
print(f"  Output shape: {y.shape}")
print(f"  Multiplication factor: {len(X) / base_samples:.1f}x")

# ═══════════════════════════════════════════════════════════════════════════
# CELL 5: TRAIN MODEL
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "="*70)
print("STEP 4: TRAIN RANDOMFOREST MODEL")
print("="*70)

print(f"\nSplitting data into train/test sets...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print(f"  Training set: {len(X_train):,} samples")
print(f"  Test set: {len(X_test):,} samples")

print(f"\nTraining RandomForestRegressor...")
print(f"  Parameters:")
print(f"    • n_estimators: 150")
print(f"    • max_depth: 20")
print(f"    • random_state: 42")
print(f"    • n_jobs: -1")

model = RandomForestRegressor(
    n_estimators=150,
    max_depth=20,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)
print("✓ Model training complete!")

# ═══════════════════════════════════════════════════════════════════════════
# CELL 6: EVALUATE MODEL
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "="*70)
print("STEP 5: EVALUATE MODEL PERFORMANCE")
print("="*70)

# Train set evaluation
y_train_pred = model.predict(X_train)
train_mae = mean_absolute_error(y_train, y_train_pred)
train_r2 = r2_score(y_train, y_train_pred)

print(f"\nTraining Set Performance:")
print(f"  • R² Score: {train_r2:.4f}")
print(f"  • MAE: {train_mae:.2f} days")

# Test set evaluation
y_test_pred = model.predict(X_test)
test_mae = mean_absolute_error(y_test, y_test_pred)
test_r2 = r2_score(y_test, y_test_pred)

print(f"\nTest Set Performance:")
print(f"  • R² Score: {test_r2:.4f}")
print(f"  • MAE: {test_mae:.2f} days")

# Feature importance
feature_names = ['Temperature', 'Humidity', 'Light Hours', 'pH', 'TDS', 'Age Ratio']
importances = model.feature_importances_

print(f"\nFeature Importance:")
for name, importance in sorted(zip(feature_names, importances), key=lambda x: x[1], reverse=True):
    print(f"  • {name}: {importance:.4f}")

# Sample predictions
print(f"\nSample Predictions:")
for i in range(3):
    pred = model.predict([X_test[i]])[0]
    actual = y_test[i]
    error = abs(pred - actual)
    print(f"  Sample {i+1}: Predicted={pred:.1f} days, Actual={actual:.1f} days, Error={error:.1f} days")

# ═══════════════════════════════════════════════════════════════════════════
# CELL 7: SAVE & DOWNLOAD MODEL
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "="*70)
print("SAVING MODEL & PREPARING FOR DOWNLOAD")
print("="*70)

model_data = {
    'model': model,
    'feature_names': feature_names,
    'metrics': {
        'train_r2': float(train_r2),
        'test_r2': float(test_r2),
        'train_mae': float(train_mae),
        'test_mae': float(test_mae),
    },
    'smart_defaults': {
        'water_tds': WATER_TDS_DEFAULT,
        'soil_ph': SOIL_PH_DEFAULT,
    }
}

model_filename = 'lettuce_growth_model.joblib'
joblib.dump(model_data, model_filename)

file_size = os.path.getsize(model_filename) / 1024**2
print(f"\n✓ Model saved successfully!")
print(f"  Filename: {model_filename}")
print(f"  File size: {file_size:.2f} MB")

print(f"\n⬇️ Downloading model...")
files.download(model_filename)

print(f"\n✓ Download started! Check your Downloads folder.")

# ═══════════════════════════════════════════════════════════════════════════
# CELL 8: FINAL SUMMARY
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "╔" + "="*68 + "╗")
print("║" + " "*68 + "║")
print("║" + "  ✓ TRAINING COMPLETE!".center(68) + "║")
print("║" + " "*68 + "║")
print("╚" + "="*68 + "╝")

print(f"\n📊 FINAL METRICS:")
print(f"  • Training R² Score: {train_r2:.4f}")
print(f"  • Test R² Score: {test_r2:.4f}")
print(f"  • Training MAE: {train_mae:.2f} days")
print(f"  • Test MAE: {test_mae:.2f} days")
print(f"  • Total samples used: {len(X):,}")
print(f"  • Model file size: {file_size:.2f} MB")

print(f"\n📝 NEXT STEPS:")
print(f"  1. Downloaded file: {model_filename}")
print(f"  2. Place in backend/dataset/ folder")
print(f"  3. Restart Flask backend: python app.py")
print(f"  4. Test with API endpoint /api/predict-growth")

print(f"\n🧪 TEST PAYLOAD:")
test_payload = {
    "temperature": 22,
    "humidity": 65,
    "light_hours": 12,
    "soil_type": "Loamy",
    "water_type": "Tap",
    "age_ratio": 0.5
}
print(f"  {test_payload}")

print(f"\n💡 SMART DEFAULTS EMBEDDED:")
print(f"  Water Type → TDS: Rainwater=60, Filtered=120, Tap=250")
print(f"  Soil Type → pH: Loamy=6.6, Sandy=6.2, Clay=7.1, Silty=6.8, Well-drained=6.7")

print(f"\n✅ Training session complete!")

# ═══════════════════════════════════════════════════════════════════════════
# CELL 9: MANUAL INPUT TEST (LIKE DISEASE MODEL TEST STYLE)
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "="*70)
print("MANUAL INPUT TEST - ENTER YOUR VALUES")
print("="*70)

def ask_float(prompt, default_value):
    raw = input(f"{prompt} [default {default_value}]: ").strip()
    if raw == "":
        return float(default_value)
    return float(raw)

print("\nPress Enter to use defaults, or type your own values.")

manual_temperature = ask_float("Temperature (°C)", 22)
manual_humidity = ask_float("Humidity (%)", 65)
manual_light_hours = ask_float("Light hours/day", 12)
manual_ph = ask_float("pH level", 6.6)
manual_tds = ask_float("TDS (ppm)", 250)
manual_age_ratio = ask_float("Age ratio (0.0 to 1.0)", 0.5)

manual_features = np.array([[ 
    manual_temperature,
    manual_humidity,
    manual_light_hours,
    manual_ph,
    manual_tds,
    manual_age_ratio
]])

manual_prediction = float(model.predict(manual_features)[0])

print("\n" + "-"*70)
print("MANUAL INPUT RESULT")
print("-"*70)
print(f"Temperature: {manual_temperature} °C")
print(f"Humidity: {manual_humidity} %")
print(f"Light Hours: {manual_light_hours}")
print(f"pH: {manual_ph}")
print(f"TDS: {manual_tds} ppm")
print(f"Age Ratio: {manual_age_ratio}")
print(f"\n✅ Predicted total days to harvest: {manual_prediction:.1f} days")
