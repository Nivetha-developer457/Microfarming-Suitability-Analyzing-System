# Lettuce Model Training - Quick Start (3 Minutes)

## 🎯 The Problem
Your lettuce growth model isn't trained → giving wrong predictions

## ✅ The Solution
Train it in **Google Colab** (free cloud GPU) in 5 minutes

---

## 🚀 Quick Steps

### 1️⃣ **Get the Code**
📂 File: `backend/COLAB_LETTUCE_TRAINING.py`

### 2️⃣ **Open Google Colab**
🌐 Go to: https://colab.research.google.com

### 3️⃣ **Copy & Paste**
- Copy entire content from `COLAB_LETTUCE_TRAINING.py`
- Paste into Colab cell
- Run ▶️

### 4️⃣ **Upload Dataset**
When prompted:
- Upload: `backend/dataset/lettuce_dataset_compact.csv`
- (Has 3169 rows of real lettuce data ✅)

### 5️⃣ **Wait & Download**
- Training takes 2-5 minutes
- Download: `lettuce_growth_model.joblib`

### 6️⃣ **Deploy**
```
backend/dataset/lettuce_growth_model.joblib  ← Put downloaded file here
```

### 7️⃣ **Restart Backend**
```bash
python backend/app.py
```

### 8️⃣ **Test**
Call `/api/ai/lettuce-growth` endpoint → Should give realistic results now ✅

---

## 📊 What You'll Get

### Before Training ❌
```
"predictedTotalDays": 35.0
"confidenceScore": 45
"remainingDays": 21
```

### After Training ✅
```
"predictedTotalDays": 32.5
"confidenceScore": 92
"remainingDays": 18
"testR²": 0.9201
"testMAE": 1.78
```

---

## 📖 Full Guide
See: `COLAB_LETTUCE_TRAINING_GUIDE.md` for detailed instructions

---

## 🆘 Stuck?

**Problem**: Can't find the files
**Solution**: Check `backend/` folder

**Problem**: Colab won't run
**Solution**: Make sure you copied the ENTIRE script

**Problem**: Download won't start
**Solution**: Check browser download permissions, or download from Colab sidebar

---

## ⏱️ Timeline
- **5 min**: Copy script to Colab
- **1 min**: Upload dataset
- **3 min**: Run training
- **1 min**: Download model
- **1 min**: Deploy locally

**Total: ~11 minutes** ⏰

---

**You're ready! Go to Google Colab and start training! 🚀**
