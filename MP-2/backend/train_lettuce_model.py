"""
Train Lettuce Growth Prediction Model
=====================================
Trains a regression model on lettuce growth data from CSV files.
This model predicts total maturity days based on environmental factors and soil conditions.
"""

import os
import math
import joblib
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error

# Configuration
DATASET_CANDIDATES = [
    'backend/dataset/lettuce_dataset_compact.csv',
    'backend/dataset/lettuce_dataset_detailed.csv',
    'backend/dataset/lettuce_dataset_column.csv',
]

OUTPUT_MODEL = 'backend/dataset/lettuce_growth_model.joblib'


def _norm_col(name):
    """Normalize column name by removing special characters and converting to lowercase"""
    return ''.join(ch.lower() for ch in str(name) if ch.isalnum())


def _pick_col(df, aliases):
    """Find column by aliases"""
    lookup = {_norm_col(c): c for c in df.columns}
    for alias in aliases:
        key = _norm_col(alias)
        if key in lookup:
            return lookup[key]
    return None


def load_dataset():
    """Load lettuce dataset from available CSV files"""
    for path in DATASET_CANDIDATES:
        if not os.path.exists(path):
            print(f"⚠️  File not found: {path}")
            continue
        
        print(f"📂 Attempting to load: {path}")
        
        for encoding in ('utf-8', 'cp1252', 'latin1'):
            try:
                df = pd.read_csv(path, encoding=encoding)
                print(f"   ✓ Loaded with encoding: {encoding}")
                
                # Identify columns
                temp_col = _pick_col(df, ['Temperature (°C)', 'Temperature (°C)', 'Temperature'])
                humidity_col = _pick_col(df, ['Humidity (%)', 'Humidity'])
                tds_col = _pick_col(df, ['TDS Value (ppm)', 'TDS'])
                ph_col = _pick_col(df, ['pH Level', 'pH'])
                growth_col = _pick_col(df, ['Growth Days', 'GrowthDays'])
                
                if not all([temp_col, humidity_col, tds_col, ph_col, growth_col]):
                    print(f"   ✗ Missing required columns. Found: {list(df.columns)}")
                    continue
                
                print(f"   ✓ Required columns found:")
                print(f"     - Temperature: {temp_col}")
                print(f"     - Humidity: {humidity_col}")
                print(f"     - TDS: {tds_col}")
                print(f"     - pH: {ph_col}")
                print(f"     - Growth Days: {growth_col}")
                
                # Clean data
                df_clean = df[[temp_col, humidity_col, tds_col, ph_col, growth_col]].copy()
                df_clean.columns = ['Temperature', 'Humidity', 'TDS', 'pH', 'GrowthDays']
                
                # Convert to numeric and drop NaN
                for col in df_clean.columns:
                    df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
                
                df_clean = df_clean.dropna()
                
                if len(df_clean) < 10:
                    print(f"   ✗ Insufficient data after cleaning: {len(df_clean)} rows")
                    continue
                
                print(f"   ✓ Dataset ready: {len(df_clean)} rows")
                return df_clean
                
            except Exception as e:
                print(f"   ✗ Error with encoding {encoding}: {e}")
                continue
    
    raise ValueError("❌ No valid dataset found!")


def month_features(month):
    """Convert month to sin/cos features for cyclical encoding"""
    month = max(1, min(12, int(month)))
    return math.sin(2 * math.pi * month / 12.0), math.cos(2 * math.pi * month / 12.0)


def prepare_features(df):
    """
    Prepare features for training.
    
    For lettuce growth, we'll generate synthetic plant age and month variations
    to create a more robust training dataset.
    
    Also include variations of water types (affecting TDS) and soil types (affecting pH)
    to train the model on these smart defaults.
    """
    
    # Smart defaults based on water type and soil type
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
    
    features = []
    targets = []
    
    print("\n📊 Generating training data...")
    print(f"   Water TDS defaults: {WATER_TDS_DEFAULT}")
    print(f"   Soil pH defaults: {SOIL_PH_DEFAULT}")
    
    # Use actual data as base, then expand with variations
    for _, row in df.iterrows():
        temp = float(row['Temperature'])
        humidity = float(row['Humidity'])
        tds = float(row['TDS'])
        ph = float(row['pH'])
        growth_days = float(row['GrowthDays'])
        
        # Generate multiple variants with different planted months, ages, water types, and soil types
        for month in range(1, 13):
            month_sin, month_cos = month_features(month)
            
            # Create variations of current age (different harvest points)
            for current_age_ratio in [0.2, 0.4, 0.6, 0.8]:  # 20%, 40%, 60%, 80% of growth
                current_age = max(1, int(growth_days * current_age_ratio))
                
                # Also vary by water type and soil type
                # This trains the model to recognize patterns with different TDS/pH values
                for water_type in ['Rainwater', 'Filtered', 'Tap']:
                    for soil_type in ['Sandy', 'Loamy', 'Clay']:
                        # Use smart defaults
                        tds_variant = WATER_TDS_DEFAULT.get(water_type, 200.0)
                        ph_variant = SOIL_PH_DEFAULT.get(soil_type, 6.6)
                        
                        feature_vector = [
                            temp,
                            humidity,
                            tds_variant,
                            ph_variant,
                            month_sin,
                            month_cos,
                            float(current_age),
                            float(month),
                        ]
                        
                        features.append(feature_vector)
                        targets.append(growth_days)
    
    X = np.array(features)
    y = np.array(targets)
    
    print(f"   Generated {len(X)} training samples")
    print(f"   Variants: 12 months × 4 age ratios × 3 water types × 3 soil types")
    print(f"   Feature shape: {X.shape}")
    print(f"   Target shape: {y.shape}")
    
    return X, y


def train_model(X, y):
    """Train regression model"""
    print("\n🔷 Training model...")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    print(f"   Training set: {len(X_train)} samples")
    print(f"   Test set: {len(X_test)} samples")
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train Random Forest (more robust than Linear Regression for this task)
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_train_scaled, y_train)
    
    # Evaluate
    y_train_pred = model.predict(X_train_scaled)
    y_test_pred = model.predict(X_test_scaled)
    
    train_mse = mean_squared_error(y_train, y_train_pred)
    test_mse = mean_squared_error(y_test, y_test_pred)
    train_r2 = r2_score(y_train, y_train_pred)
    test_r2 = r2_score(y_test, y_test_pred)
    train_mae = mean_absolute_error(y_train, y_train_pred)
    test_mae = mean_absolute_error(y_test, y_test_pred)
    
    print(f"\n📈 Model Performance:")
    print(f"   Training R²: {train_r2:.4f}")
    print(f"   Testing R²:  {test_r2:.4f}")
    print(f"   Training MAE: {train_mae:.2f} days")
    print(f"   Testing MAE:  {test_mae:.2f} days")
    print(f"   Training RMSE: {np.sqrt(train_mse):.2f} days")
    print(f"   Testing RMSE:  {np.sqrt(test_mse):.2f} days")
    
    # Feature importance
    feature_names = [
        'Temperature', 'Humidity', 'TDS', 'pH',
        'month_sin', 'month_cos', 'current_age_days', 'planting_month'
    ]
    
    importance_df = pd.DataFrame({
        'feature': feature_names,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print(f"\n🎯 Feature Importance:")
    for idx, row in importance_df.iterrows():
        print(f"   {row['feature']}: {row['importance']:.4f}")
    
    return model, scaler


def save_model_artifact(model, scaler):
    """Save model and metadata"""
    print(f"\n💾 Saving model to {OUTPUT_MODEL}...")
    
    # Calculate medians from training for fallback
    medians = {}
    
    artifact = {
        'model': model,
        'scaler': scaler,
        'feature_cols': [
            'Temperature (°C)', 'Humidity (%)', 'TDS Value (ppm)', 'pH Level',
            'month_sin', 'month_cos'
        ],
        'medians': medians,
        'model_type': 'RandomForestRegressor',
        'version': '2.0',
    }
    
    os.makedirs(os.path.dirname(OUTPUT_MODEL), exist_ok=True)
    joblib.dump(artifact, OUTPUT_MODEL)
    
    print(f"   ✓ Model saved successfully!")
    
    # Verify
    loaded = joblib.load(OUTPUT_MODEL)
    print(f"   ✓ Model verification: {type(loaded['model']).__name__}")


def main():
    print("=" * 60)
    print("Lettuce Growth Prediction Model Training")
    print("=" * 60)
    
    try:
        # Load dataset
        df = load_dataset()
        
        print(f"\n✓ Dataset Statistics:")
        print(f"   Temperature: {df['Temperature'].min():.1f} - {df['Temperature'].max():.1f}°C")
        print(f"   Humidity: {df['Humidity'].min():.1f} - {df['Humidity'].max():.1f}%")
        print(f"   TDS: {df['TDS'].min():.1f} - {df['TDS'].max():.1f} ppm")
        print(f"   pH: {df['pH'].min():.1f} - {df['pH'].max():.1f}")
        print(f"   Growth Days: {df['GrowthDays'].min():.1f} - {df['GrowthDays'].max():.1f} days")
        
        # Prepare features
        X, y = prepare_features(df)
        
        # Train model
        model, scaler = train_model(X, y)
        
        # Save
        save_model_artifact(model, scaler)
        
        print("\n" + "=" * 60)
        print("✅ Training Complete!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)


if __name__ == '__main__':
    main()
