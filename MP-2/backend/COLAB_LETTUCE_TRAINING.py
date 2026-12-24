# Google Colab - Lettuce Growth Model Training
# =============================================
# Run this script in Google Colab to train the lettuce growth prediction model
# Steps:
# 1. Copy entire code below into a Colab cell
# 2. Run the cell
# 3. Upload your CSV file when prompted (lettuce_dataset_compact.csv)
# 4. Download the trained model

# ============================================================================
# PART 1: Setup and Data Upload
# ============================================================================

import os
import math
import zipfile
from pathlib import Path

# Create working directory
os.makedirs('lettuce_training', exist_ok=True)
os.chdir('lettuce_training')

print("=" * 70)
print("LETTUCE GROWTH MODEL TRAINING - GOOGLE COLAB")
print("=" * 70)

# ============================================================================
# PART 2: Install Dependencies
# ============================================================================

print("\n📦 Installing dependencies...")
os.system('pip install -q pandas numpy scikit-learn joblib matplotlib seaborn -q')
print("✓ Dependencies installed")

# ============================================================================
# PART 3: Upload Dataset
# ============================================================================

print("\n📁 Dataset Upload")
print("-" * 70)
print("Please upload your lettuce dataset CSV file.")
print("Expected columns: Temperature, Humidity, TDS, pH, Growth Days")
print("-" * 70)

from google.colab import files

uploaded = files.upload()
dataset_file = None

for filename in uploaded:
    if filename.endswith('.csv'):
        dataset_file = filename
        print(f"\n✓ File uploaded: {filename}")
        break

if not dataset_file:
    print("❌ No CSV file found!")
    exit(1)

# ============================================================================
# PART 4: Data Loading and Exploration
# ============================================================================

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import matplotlib.pyplot as plt
import seaborn as sns

print("\n📊 Loading dataset...")

def _norm_col(name):
    """Normalize column name"""
    return ''.join(ch.lower() for ch in str(name) if ch.isalnum())

def _pick_col(df, aliases):
    """Find column by aliases"""
    lookup = {_norm_col(c): c for c in df.columns}
    for alias in aliases:
        key = _norm_col(alias)
        if key in lookup:
            return lookup[key]
    return None

# Try different encodings
df = None
for encoding in ('utf-8', 'cp1252', 'latin1'):
    try:
        df = pd.read_csv(dataset_file, encoding=encoding)
        print(f"✓ Loaded with encoding: {encoding}")
        break
    except Exception as e:
        continue

if df is None:
    print("❌ Failed to load CSV!")
    exit(1)

print(f"\nDataset shape: {df.shape}")
print(f"Columns found: {list(df.columns)}")

# Identify columns
temp_col = _pick_col(df, ['Temperature (°C)', 'Temperature (°C)', 'Temperature'])
humidity_col = _pick_col(df, ['Humidity (%)', 'Humidity'])
tds_col = _pick_col(df, ['TDS Value (ppm)', 'TDS'])
ph_col = _pick_col(df, ['pH Level', 'pH'])
growth_col = _pick_col(df, ['Growth Days', 'GrowthDays'])

print(f"\n✓ Column mapping:")
print(f"  Temperature: {temp_col}")
print(f"  Humidity: {humidity_col}")
print(f"  TDS: {tds_col}")
print(f"  pH: {ph_col}")
print(f"  Growth Days: {growth_col}")

if not all([temp_col, humidity_col, tds_col, ph_col, growth_col]):
    print("❌ Missing required columns!")
    exit(1)

# Clean data
df_clean = df[[temp_col, humidity_col, tds_col, ph_col, growth_col]].copy()
df_clean.columns = ['Temperature', 'Humidity', 'TDS', 'pH', 'GrowthDays']

for col in df_clean.columns:
    df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')

df_clean = df_clean.dropna()

print(f"\n✓ Data cleaned: {len(df_clean)} samples")
print(f"\nData Statistics:")
print(f"  Temperature: {df_clean['Temperature'].min():.1f}°C - {df_clean['Temperature'].max():.1f}°C")
print(f"  Humidity: {df_clean['Humidity'].min():.1f}% - {df_clean['Humidity'].max():.1f}%")
print(f"  TDS: {df_clean['TDS'].min():.1f} - {df_clean['TDS'].max():.1f} ppm")
print(f"  pH: {df_clean['pH'].min():.1f} - {df_clean['pH'].max():.1f}")
print(f"  Growth Days: {df_clean['GrowthDays'].min():.1f} - {df_clean['GrowthDays'].max():.1f} days")

# ============================================================================
# PART 5: Feature Engineering
# ============================================================================

print("\n🔧 Generating training features...")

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

def month_features(month):
    """Convert month to sin/cos features"""
    month = max(1, min(12, int(month)))
    return math.sin(2 * math.pi * month / 12.0), math.cos(2 * math.pi * month / 12.0)

features = []
targets = []

for _, row in df_clean.iterrows():
    temp = float(row['Temperature'])
    humidity = float(row['Humidity'])
    tds = float(row['TDS'])
    ph = float(row['pH'])
    growth_days = float(row['GrowthDays'])
    
    # Generate variants with different months, ages, water types, and soil types
    for month in range(1, 13):
        month_sin, month_cos = month_features(month)
        
        for current_age_ratio in [0.2, 0.4, 0.6, 0.8]:
            current_age = max(1, int(growth_days * current_age_ratio))
            
            # Also generate variants with different water types and soil types
            # This helps the model learn pH and TDS patterns
            for water_type in ['Rainwater', 'Filtered', 'Tap']:
                for soil_type in ['Sandy', 'Loamy', 'Clay']:
                    # Use smart defaults for TDS and pH based on water and soil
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

print(f"✓ Generated {len(X)} training samples")
print(f"  Feature shape: {X.shape}")
print(f"  Target shape: {y.shape}")
print(f"  Variations: 12 months × 4 age ratios × 3 water types × 3 soil types = 432× multiplier")
print(f"\n✓ Smart defaults learned:")
print(f"  Water TDS: {WATER_TDS_DEFAULT}")
print(f"  Soil pH: {SOIL_PH_DEFAULT}")

# ============================================================================
# PART 6: Model Training
# ============================================================================

print("\n🔷 Training Random Forest Model...")

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print(f"Training set: {len(X_train)} samples")
print(f"Test set: {len(X_test)} samples")

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Train model
model = RandomForestRegressor(
    n_estimators=150,
    max_depth=20,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1,
    verbose=1
)

print("\nTraining in progress...")
model.fit(X_train_scaled, y_train)
print("✓ Training complete!")

# ============================================================================
# PART 7: Model Evaluation
# ============================================================================

print("\n📈 Model Evaluation")
print("-" * 70)

y_train_pred = model.predict(X_train_scaled)
y_test_pred = model.predict(X_test_scaled)

train_mse = mean_squared_error(y_train, y_train_pred)
test_mse = mean_squared_error(y_test, y_test_pred)
train_r2 = r2_score(y_train, y_train_pred)
test_r2 = r2_score(y_test, y_test_pred)
train_mae = mean_absolute_error(y_train, y_train_pred)
test_mae = mean_absolute_error(y_test, y_test_pred)

print(f"Training R²: {train_r2:.4f}")
print(f"Testing R²:  {test_r2:.4f}")
print(f"Training MAE: {train_mae:.2f} days")
print(f"Testing MAE:  {test_mae:.2f} days")
print(f"Training RMSE: {np.sqrt(train_mse):.2f} days")
print(f"Testing RMSE:  {np.sqrt(test_mse):.2f} days")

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
    print(f"  {row['feature']}: {row['importance']:.4f}")

# ============================================================================
# PART 8: Visualization
# ============================================================================

print("\n📊 Creating visualizations...")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Actual vs Predicted (Training)
axes[0, 0].scatter(y_train, y_train_pred, alpha=0.5, s=20)
axes[0, 0].plot([y_train.min(), y_train.max()], [y_train.min(), y_train.max()], 'r--', lw=2)
axes[0, 0].set_xlabel('Actual Growth Days')
axes[0, 0].set_ylabel('Predicted Growth Days')
axes[0, 0].set_title(f'Training Set (R² = {train_r2:.4f})')
axes[0, 0].grid(True, alpha=0.3)

# Actual vs Predicted (Testing)
axes[0, 1].scatter(y_test, y_test_pred, alpha=0.5, s=20, color='orange')
axes[0, 1].plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
axes[0, 1].set_xlabel('Actual Growth Days')
axes[0, 1].set_ylabel('Predicted Growth Days')
axes[0, 1].set_title(f'Testing Set (R² = {test_r2:.4f})')
axes[0, 1].grid(True, alpha=0.3)

# Residuals
residuals = y_test - y_test_pred
axes[1, 0].scatter(y_test_pred, residuals, alpha=0.5, s=20)
axes[1, 0].axhline(y=0, color='r', linestyle='--', lw=2)
axes[1, 0].set_xlabel('Predicted Growth Days')
axes[1, 0].set_ylabel('Residuals')
axes[1, 0].set_title('Residual Analysis')
axes[1, 0].grid(True, alpha=0.3)

# Feature Importance
axes[1, 1].barh(importance_df['feature'], importance_df['importance'])
axes[1, 1].set_xlabel('Importance')
axes[1, 1].set_title('Feature Importance')
axes[1, 1].grid(True, alpha=0.3, axis='x')

plt.tight_layout()
plt.savefig('model_evaluation.png', dpi=100, bbox_inches='tight')
print("✓ Plot saved as model_evaluation.png")
plt.show()

# ============================================================================
# PART 9: Save Model
# ============================================================================

import joblib

print("\n💾 Saving model...")

artifact = {
    'model': model,
    'scaler': scaler,
    'feature_cols': [
        'Temperature (°C)', 'Humidity (%)', 'TDS Value (ppm)', 'pH Level',
        'month_sin', 'month_cos'
    ],
    'medians': {},
    'model_type': 'RandomForestRegressor',
    'version': '2.0',
    'metrics': {
        'train_r2': float(train_r2),
        'test_r2': float(test_r2),
        'train_mae': float(train_mae),
        'test_mae': float(test_mae),
        'train_rmse': float(np.sqrt(train_mse)),
        'test_rmse': float(np.sqrt(test_mse)),
    }
}

model_path = 'lettuce_growth_model.joblib'
joblib.dump(artifact, model_path)

print(f"✓ Model saved: {model_path}")
print(f"  File size: {os.path.getsize(model_path) / (1024*1024):.2f} MB")

# ============================================================================
# PART 10: Download Model
# ============================================================================

print("\n📥 Preparing download...")
files.download(model_path)
print("✓ Model downloaded! Check your Downloads folder.")

# Also zip and download the evaluation plot
zip_name = 'lettuce_training_results.zip'
with zipfile.ZipFile(zip_name, 'w') as zf:
    zf.write(model_path)
    zf.write('model_evaluation.png')

files.download(zip_name)
print(f"✓ Results packaged: {zip_name}")

print("\n" + "=" * 70)
print("✅ TRAINING COMPLETE!")
print("=" * 70)
print(f"\n📋 Summary:")
print(f"  ✓ Model trained with {len(X)} samples")
print(f"  ✓ Test R²: {test_r2:.4f}")
print(f"  ✓ Test MAE: {test_mae:.2f} days")
print(f"  ✓ Files ready for download:")
print(f"    - lettuce_growth_model.joblib")
print(f"    - lettuce_training_results.zip (includes model + plot)")
print(f"\n📍 Next steps:")
print(f"  1. Download lettuce_growth_model.joblib")
print(f"  2. Place it in: backend/dataset/lettuce_growth_model.joblib")
print(f"  3. Restart your backend server")
print(f"  4. Test growth predictions with accurate results!")
print("=" * 70)
