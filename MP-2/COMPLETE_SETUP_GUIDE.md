# 🍅 Complete Setup Guide: Tomato Leaf Disease Detection System

## Full Walkthrough from Start to Finish

---

## 📋 Overview

This guide will walk you through:
1. ✅ Understanding the system architecture
2. ✅ Setting up the training environment
3. ✅ Analyzing your dataset
4. ✅ Training the model in Google Colab
5. ✅ Deploying locally
6. ✅ Testing the system

**Duration**: ~3-4 hours (mostly automatic training)

---

## 🎯 PHASE 1: Understand the System Architecture

### What You'll Have

```
📱 FRONTEND (React/Vite)
   ↓ Upload leaf image
   ↓
🔌 BACKEND API (Flask/Python)
   ├─ Image preprocessing
   ├─ Tomato validation (rejects non-tomato)
   ├─ Healthy leaf comparison
   └─ CNN model prediction
   ↓
🧠 AI MODEL (CNN - TensorFlow/Keras)
   ├─ Trained on: 10 tomato disease classes
   ├─ Input: 224×224 RGB image
   └─ Output: Disease class + confidence
   ↓
📊 RESULTS Display
   ├─ Disease name
   ├─ Confidence score
   ├─ Treatment recommendations
   ├─ Prevention tips
   └─ Leaf health analysis
```

### Key Components

| Component | Purpose | Status |
|-----------|---------|--------|
| `app.py` | Flask backend server | ✅ Ready |
| `cnn_disease_model.py` | Model inference + validation | ✅ Ready |
| `healthy_baseline.py` | Healthy leaf analysis | ✅ Ready |
| `tomato_full_model.keras` | **Needs training** | ⚠️ Untrained |
| React Frontend | Web interface | ✅ Ready |

---

## ✅ PHASE 2: Verify Local Setup

### Step 2.1: Check Python Environment

```powershell
cd "d:\Nivetha\Mini Project  2"

# Activate environment
& "MP-2\.venv\Scripts\Activate.ps1"

# Verify Python
python --version
# Should show: Python 3.13.3

# Verify packages
pip list | findstr "tensorflow flask pillow"
# Should show: tensorflow, flask, pillow installed
```

### Step 2.2: Check File Structure

```powershell
# Verify key files exist
Test-Path "MP-2\backend\ai\cnn_disease_model.py"           # ✅ Should be True
Test-Path "MP-2\backend\ai\healthy_baseline.py"           # ✅ Should be True
Test-Path "MP-2\backend\dataset\tomato_full_model.keras"  # ✅ Should be True
Test-Path "MP-2\project\src\App.tsx"                      # ✅ Should be True

# Test model loading
python -c "import tensorflow as tf; model = tf.keras.models.load_model('MP-2\backend\dataset\tomato_full_model.keras'); print('✅ Model loads')" 2>&1 | findstr "✅"
```

---

## 📊 PHASE 3: Analyze Your Dataset (Local)

### Step 3.1: Get Dataset

You'll need the `tomatoleaf.zip` file (178.9 MB) containing:
```
tomatoleaf/
├── Tomato_Bacterial_spot/
├── Tomato_Early_blight/
├── Tomato_Late_blight/
├── Tomato_Leaf_Mold/
├── Tomato_Septoria_leaf_spot/
├── Tomato_Spider_mites_Two_spotted_spider_mite/
├── Tomato_Target_Spot/
├── Tomato_Tomato_mosaic_virus/
├── Tomato_Tomato_YellowLeaf_Curl_Virus/
└── Tomato_healthy/  ← This is the ANCHOR
```

### Step 3.2: Extract and Analyze

```powershell
# Extract zip (if needed)
# Place tomatoleaf folder in a accessible location

# Run analysis
cd "MP-2\backend"
python analyze_healthy_leaves.py

# Output shows:
# 🍅 ANALYZING DATASET FOR HEALTHY LEAF BASELINE
# 
# 🟢 Green Coverage: 65.2%  ← KEY for tomato
# 🟤 Disease Spots: 2.1%    ← Healthy indicator
# 🎨 Hue: 48°              ← Tomato signature
# 💫 Saturation: 142
# ☀️ Brightness: 145
```

**What This Tells You:**
- ✅ Dataset is valid and readable
- ✅ Shows healthy leaf profile (the ANCHOR)
- ✅ Confirms tomato leaf characteristics
- ✅ Identifies diseased patterns

---

## 🚀 PHASE 4: Train Model in Google Colab

### Step 4.1: Prepare Google Drive

1. Go to **Google Drive**: https://drive.google.com
2. Upload `tomatoleaf.zip` to the root
3. Note the path: `My Drive/tomatoleaf.zip`

### Step 4.2: Open Colab Notebook

1. Go to **Google Colab**: https://colab.research.google.com
2. Create new notebook
3. Select **GPU runtime**: `Runtime → Change runtime type → GPU`

### Step 4.3: Copy & Run Training Code

**From**: [ADVANCED_TRAINING_WITH_HEALTHY_ANCHOR.md](../ADVANCED_TRAINING_WITH_HEALTHY_ANCHOR.md)

Copy each cell and run sequentially:

#### Cell 1: Setup
```python
from google.colab import drive
drive.mount('/content/drive')

!pip install tensorflow scikit-image -q

import tensorflow as tf
print(f"TensorFlow: {tf.__version__}")
print(f"GPU: {bool(tf.config.list_physical_devices('GPU'))}")
```

#### Cell 2-10: Follow the guide
[See ADVANCED_TRAINING_WITH_HEALTHY_ANCHOR.md for all cells]

### Step 4.4: Monitor Training

```
Epoch 1/80
🟢 Looking for patterns in healthy leaves
🟔 Training accuracy: 20%

Epoch 20/80
🟡 Learning disease variations
🟔 Validation accuracy: 45%

Epoch 50/80
🟢 Strong patterns emerging
🟔 Accuracy: 75% → Your model is learning!

Epoch 80/80
✅ Training complete!
🎯 Validation accuracy: 82%+ (Target: 80%+)
```

### Step 4.5: Download Model

1. **In Colab file panel** (left side)
2. Find `tomato_full_model.keras`
3. Right-click → **Download**
4. Save to: `MP-2\backend\dataset\`

---

## 🔧 PHASE 5: Deploy Locally

### Step 5.1: Replace Model File

```powershell
# STOP the backend if running!

# Copy downloaded model
Copy-Item "path\to\downloaded\tomato_full_model.keras" `
          "MP-2\backend\dataset\tomato_full_model.keras" `
          -Force

# Verify
Get-Item "MP-2\backend\dataset\tomato_full_model.keras"
# Should show recent date (today's date)
```

### Step 5.2: Start Backend Server

```powershell
cd "MP-2\backend"

# Activate environment
& "..\..\.venv\Scripts\Activate.ps1"

# Start Flask server
python app.py

# Expected output:
# [CNN] Loading Colab-trained model from: dataset/tomato_full_model.keras
# [CNN] Detected input size: (224, 224)
# [CNN] Model loaded successfully
# * Running on http://localhost:5000
```

### Step 5.3: Start Frontend Server

**In a NEW terminal:**

```powershell
cd "MP-2\project"

# Start development server
npm run dev

# Expected output:
# ➜ Local: http://localhost:5173/
```

---

## 🧪 PHASE 6: Test the System

### Test 6.1: Test API Directly

**In a NEW terminal:**

```powershell
cd "MP-2\backend"

# Test with a healthy leaf image (if you have one)
python -c "
from ai.cnn_disease_model import analyze_plant_health_cnn
with open('path/to/healthy_leaf.jpg', 'rb') as f:
    result = analyze_plant_health_cnn(f.read(), 'tomato')
    print('Result:', result.get('healthStatus'))
    print('Confidence:', result.get('confidenceScore'))
"

# Expected:
# Result: Healthy
# Confidence: 85.3
```

### Test 6.2: Test Web Interface

1. Open browser: **http://localhost:5173**
2. **Upload a tomato leaf image**
3. Expected results:

#### ✅ If Healthy Tomato Leaf:
```
✅ HEALTHY
Confidence: 87%
"Your tomato leaf is completely healthy!"
```

#### ✅ If Diseased Leaf:
```
DISEASED: Late Blight
Confidence: 92%
Treatment: Apply fungicide...
Prevention: Improve air circulation...
```

#### ❌ If Non-Tomato Leaf (Potato, Pepper, etc.):
```
⛔ NOT A TOMATO LEAF
"This does not appear to be a tomato leaf. 
The model only analyzes TOMATO leaves."
```

### Test 6.3: Test Multiple Images

Create a small test set:
- ✅ Healthy tomato leaf → Should show HEALTHY
- ✅ Late blight diseased → Should show LATE BLIGHT
- ❌ Potato leaf → Should REJECT
- ❌ Pepper leaf → Should REJECT
- ❌ Hand/human → Should REJECT
- ❌ Blurry/dark → Should REJECT

---

## 📊 Verification Checklist

### Pre-Training
- [ ] Python 3.13.3 installed
- [ ] TensorFlow 2.21.0 installed
- [ ] `tomatoleaf.zip` ready
- [ ] Google Drive ready
- [ ] Google Colab GPU enabled

### Post-Training
- [ ] Model training epochs: ≥ 70
- [ ] Validation accuracy: ≥ 80%
- [ ] Training accuracy: ≥ 88%
- [ ] Model downloaded to PC

### Deployment
- [ ] Model file replaced in `backend/dataset/`
- [ ] Backend starts without errors
- [ ] Frontend server starts on port 5173
- [ ] API responds to requests

### Testing
- [ ] Healthy leaves show "HEALTHY"
- [ ] Diseased leaves show disease name
- [ ] Non-tomato leaves show rejection message
- [ ] Model confidence scores reasonable (not all 50%)

---

## 🎯 Expected Behavior After Setup

### ✅ Correct Predictions (After Training)

| Input | Expected Output |
|-------|-----------------|
| 🍅 Healthy tomato | ✅ HEALTHY (87%) |
| 🍅 Late blight | ✅ LATE BLIGHT (92%) |
| 🍅 Early blight | ✅ EARLY BLIGHT (88%) |
| 🥔 Potato leaf | ❌ Not a tomato leaf |
| 🌶️ Pepper leaf | ❌ Not a tomato leaf |
| 🤚 Human hand | ❌ Human presence detected |
| 🌑 Dark image | ❌ Image too dark |

### ✗ Incorrect Predictions (Before Training)

Model is currently **untrained** - all predictions are ~8.5% per class:
```
Healthy: 23.2%
All diseases: 8.5% each
← This is WRONG! Random distribution!
```

**This fixes after training.** ✅

---

## ⚠️ Common Issues & Solutions

### Issue: "Model not found"
```
Error: No model file found
Solution: Check file exists at MP-2/backend/dataset/tomato_full_model.keras
```

### Issue: "API returns all 50% confidence"
```
Error: Model predictions are uniform
Reason: Model is untrained/not replaced
Solution: Complete Step 5.1 - replace with trained model
```

### Issue: "Port 5000 already in use"
```
Error: Address already in use
Solution: Kill previous process or use different port
powershell: netstat -ano | findstr :5000
```

### Issue: "GPU out of memory in Colab"
```
Error: CUDA out of memory
Solution: Reduce batch size from 32 to 16 in training cells
```

---

## 🚀 Quick Start Timeline

| Step | Time | Status |
|------|------|--------|
| Phase 1-2 (Setup) | 15 min | ⚡ Quick |
| Phase 3 (Analyze) | 5 min | ⚡ Quick |
| Phase 4 (Train) | 2-3 hrs | ⏱️ Background |
| Phase 5 (Deploy) | 10 min | ⚡ Quick |
| Phase 6 (Test) | 20 min | ⚡ Quick |
| **TOTAL** | **~3 hours** | ✅ Ready! |

---

## 📞 Getting Help

If something doesn't work:

1. **Check logs**:
   ```powershell
   # Backend logs
   Get-Content "MP-2\backend\backend_log.txt" -Tail 20
   ```

2. **Test components individually**:
   ```powershell
   # Test model loading
   python "MP-2\backend\test_colab_integration.py"
   
   # Test healthy baseline
   python "MP-2\backend\test_healthy_baseline.py"
   ```

3. **Verify dependencies**:
   ```powershell
   pip list | findstr "tensorflow keras flask pillow numpy"
   ```

---

## ✅ You're Ready!

Follow the phases in order and you'll have a fully working tomato leaf disease detection system:

1. ✅ Understands system architecture
2. ✅ Only detects tomato leaves (rejects others)
3. ✅ Accurately identifies diseases
4. ✅ Provides treatment recommendations
5. ✅ Compares with healthy baseline

**Next Step**: Start Phase 4 - Train your model in Google Colab! 🚀
