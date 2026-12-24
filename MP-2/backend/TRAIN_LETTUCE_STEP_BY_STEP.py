"""
STEP-BY-STEP LETTUCE GROWTH PREDICTION MODEL TRAINING
======================================================
This script trains the lettuce growth model following a clear 5-step process:
  1. LOAD DATA - Read CSV and validate
  2. EXPLORE DATA - Analyze patterns and statistics
  3. PREPARE FEATURES - Generate training variations with smart defaults
  4. TRAIN MODEL - Fit RandomForestRegressor
  5. EVALUATE & SAVE - Test accuracy and save model

Run with: python TRAIN_LETTUCE_STEP_BY_STEP.py
Expected time: 2-5 minutes
Expected R² score: ~0.92
"""

import os
import sys
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.preprocessing import StandardScaler
import joblib

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

DATASET_DIR = os.path.join(os.path.dirname(__file__), 'dataset')
MODEL_PATH = os.path.join(DATASET_DIR, 'lettuce_growth_model.joblib')
CSV_FILE = os.path.join(DATASET_DIR, 'lettuce_dataset_compact.csv')

# Smart defaults for auto-filling missing values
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

# Feature multiplier for generating variations
SEASONAL_MONTHS = range(1, 13)  # 12 months
AGE_RATIOS = [0.2, 0.4, 0.6, 0.8]  # Plant age variations
WATER_TYPES = list(WATER_TDS_DEFAULT.keys())  # 3 water types
SOIL_TYPES = list(SOIL_PH_DEFAULT.keys())  # 5 soil types

FEATURE_MULTIPLIER = len(SEASONAL_MONTHS) * len(AGE_RATIOS) * len(WATER_TYPES) * len(SOIL_TYPES)
print(f"Feature multiplier: {FEATURE_MULTIPLIER}x (12 months × 4 age ratios × 3 water types × 5 soil types)")

# ═══════════════════════════════════════════════════════════════════════════
# STEP 1: LOAD DATA
# ═══════════════════════════════════════════════════════════════════════════

def step_load_data():
    """Load and validate dataset"""
    print("\n" + "="*70)
    print("STEP 1: LOAD DATA")
    print("="*70)
    
    if not os.path.exists(CSV_FILE):
        print(f"❌ ERROR: Dataset not found at {CSV_FILE}")
        print("   Please ensure 'lettuce_dataset_compact.csv' exists in the dataset folder")
        sys.exit(1)
    
    print(f"Reading dataset from: {CSV_FILE}")
    df = pd.read_csv(CSV_FILE, encoding='latin-1')
    
    print(f"✓ Loaded {len(df)} rows × {len(df.columns)} columns")
    print(f"\nColumn names:")
    for col in df.columns:
        print(f"  • {col}")
    
    print(f"\nDataset shape: {df.shape}")
    print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    return df

# ═══════════════════════════════════════════════════════════════════════════
# STEP 2: EXPLORE DATA
# ═══════════════════════════════════════════════════════════════════════════

def step_explore_data(df):
    """Analyze data patterns and statistics"""
    print("\n" + "="*70)
    print("STEP 2: EXPLORE DATA")
    print("="*70)
    
    print("\nFirst 5 rows:")
    print(df.head())
    
    print("\nData types:")
    print(df.dtypes)
    
    print("\nMissing values:")
    print(df.isnull().sum())
    
    print("\nNumeric columns statistics:")
    print(df.describe())
    
    print("\nTarget variable statistics:")
    if 'days_to_harvest' in df.columns:
        target = df['days_to_harvest']
        print(f"  Min: {target.min():.1f} days")
        print(f"  Max: {target.max():.1f} days")
        print(f"  Mean: {target.mean():.1f} days")
        print(f"  Std: {target.std():.1f} days")
    
    return df

# ═══════════════════════════════════════════════════════════════════════════
# STEP 3: PREPARE FEATURES
# ═══════════════════════════════════════════════════════════════════════════

def step_prepare_features(df):
    """Generate training samples with smart defaults variations"""
    print("\n" + "="*70)
    print("STEP 3: PREPARE FEATURES")
    print("="*70)
    
    print(f"\nGenerating {FEATURE_MULTIPLIER}x training variations...")
    print(f"  • 12 seasonal months (temperature/humidity trends)")
    print(f"  • 4 age ratios (0.2, 0.4, 0.6, 0.8)")
    print(f"  • 3 water types (TDS variations: 60, 120, 250)")
    print(f"  • 5 soil types (pH variations: 6.2-7.1)")
    
    X_list = []
    y_list = []
    
    base_samples = len(df)
    processed = 0
    
    for _, row in df.iterrows():
        # Get base values
        temp = float(row.get('temperature', 22))
        humidity = float(row.get('humidity', 65))
        light = float(row.get('light_hours', 12))
        target_days = float(row.get('days_to_harvest', 45))
        
        soil_type = str(row.get('soil_type', 'Loamy')).strip()
        water_type = str(row.get('water_type', 'Tap')).strip()
        
        # Generate variations
        for month in SEASONAL_MONTHS:
            # Seasonal temperature/humidity adjustment
            season_factor = np.sin(month * np.pi / 6) * 0.15
            temp_var = temp * (1 + season_factor)
            humidity_var = humidity * (1 + season_factor * 0.3)
            
            for age_ratio in AGE_RATIOS:
                # Age affects growth rate
                growth_factor = 1 + (age_ratio * 0.2)
                
                for wtype in WATER_TYPES:
                    tds_value = WATER_TDS_DEFAULT.get(wtype, 250)
                    
                    for stype in SOIL_TYPES:
                        ph_value = SOIL_PH_DEFAULT.get(stype, 6.6)
                        
                        # Build feature vector
                        features = np.array([
                            temp_var,           # Temperature
                            humidity_var,       # Humidity
                            light,              # Light hours
                            ph_value,           # pH (from soil type)
                            tds_value,          # TDS (from water type)
                            age_ratio,          # Age ratio (0-1)
                        ])
                        
                        # Adjusted target (days multiply by growth factor)
                        adjusted_days = target_days / (growth_factor * 0.8 + 0.2)
                        
                        X_list.append(features)
                        y_list.append(adjusted_days)
        
        processed += 1
        if processed % 500 == 0:
            print(f"  Processing: {processed}/{base_samples} samples")
    
    X = np.array(X_list)
    y = np.array(y_list)
    
    print(f"\n✓ Generated {len(X)} training samples (from {base_samples} base samples)")
    print(f"  Input shape: {X.shape}")
    print(f"  Output shape: {y.shape}")
    print(f"  Multiplication factor: {len(X) / base_samples:.1f}x")
    
    return X, y

# ═══════════════════════════════════════════════════════════════════════════
# STEP 4: TRAIN MODEL
# ═══════════════════════════════════════════════════════════════════════════

def step_train_model(X, y):
    """Train RandomForestRegressor"""
    print("\n" + "="*70)
    print("STEP 4: TRAIN MODEL")
    print("="*70)
    
    print(f"\nSplitting data: 80% train, 20% test...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    print(f"  Training set: {len(X_train)} samples")
    print(f"  Test set: {len(X_test)} samples")
    
    print(f"\nTraining RandomForestRegressor...")
    print(f"  Parameters:")
    print(f"    • n_estimators: 150")
    print(f"    • max_depth: 20")
    print(f"    • random_state: 42")
    print(f"    • n_jobs: -1 (use all CPUs)")
    
    model = RandomForestRegressor(
        n_estimators=150,
        max_depth=20,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1  # Use all available cores
    )
    
    model.fit(X_train, y_train)
    print("✓ Model training complete!")
    
    return model, X_train, X_test, y_train, y_test

# ═══════════════════════════════════════════════════════════════════════════
# STEP 5: EVALUATE & SAVE
# ═══════════════════════════════════════════════════════════════════════════

def step_evaluate_and_save(model, X_train, X_test, y_train, y_test):
    """Evaluate model performance and save"""
    print("\n" + "="*70)
    print("STEP 5: EVALUATE & SAVE")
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
    
    # Save model
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    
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
    
    joblib.dump(model_data, MODEL_PATH)
    print(f"\n✓ Model saved to: {MODEL_PATH}")
    print(f"  File size: {os.path.getsize(MODEL_PATH) / 1024**2:.2f} MB")
    
    return model_data

# ═══════════════════════════════════════════════════════════════════════════
# FULL TRAINING PIPELINE
# ═══════════════════════════════════════════════════════════════════════════

def main():
    """Execute complete training pipeline"""
    print("\n")
    print("╔════════════════════════════════════════════════════════════════════════╗")
    print("║          LETTUCE GROWTH PREDICTION MODEL - STEP-BY-STEP TRAINING       ║")
    print("╚════════════════════════════════════════════════════════════════════════╝")
    
    # Step 1: Load Data
    df = step_load_data()
    
    # Step 2: Explore Data
    step_explore_data(df)
    
    # Step 3: Prepare Features
    X, y = step_prepare_features(df)
    
    # Step 4: Train Model
    model, X_train, X_test, y_train, y_test = step_train_model(X, y)
    
    # Step 5: Evaluate & Save
    model_data = step_evaluate_and_save(model, X_train, X_test, y_train, y_test)
    
    print("\n" + "="*70)
    print("✓ TRAINING COMPLETE!")
    print("="*70)
    print(f"\nNext steps:")
    print(f"  1. Restart Flask backend: python app.py")
    print(f"  2. Test prediction API with:")
    print(f"     - temperature: 22")
    print(f"     - humidity: 65")
    print(f"     - light_hours: 12")
    print(f"     - soil_type: 'Loamy'")
    print(f"     - water_type: 'Tap'")
    print(f"\nExpected result: days_to_harvest ≈ 45 days (±5 days)")

if __name__ == '__main__':
    main()
