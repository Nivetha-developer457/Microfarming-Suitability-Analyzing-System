import numpy as np, joblib, os
from PIL import Image
from train_disease_model import extract_features, DATASET_DIR
from sklearn.metrics import classification_report

md = joblib.load('ai/plant_disease_model.pkl')
clf = md['model']
cn  = md['class_names']

X, y = [], []
for ci, cls in enumerate(cn):
    folder = os.path.join(DATASET_DIR, cls)
    if not os.path.isdir(folder):
        continue
    count = 0
    for f in os.listdir(folder):
        if count >= 100:
            break
        try:
            with Image.open(os.path.join(folder, f)) as img:
                X.append(extract_features(img))
                y.append(ci)
                count += 1
        except:
            pass

X, y = np.array(X), np.array(y)
preds = clf.predict(X)
report = classification_report(y, preds, target_names=cn, output_dict=True)
print("Per-class results (Potato / Pepper):")
for k in cn:
    if 'potato' in k.lower() or 'pepper' in k.lower() or 'tomato_l' in k.lower():
        r = report.get(k, {})
        prec = r.get('precision', 0)
        rec  = r.get('recall', 0)
        print(f"  {k[:50]:50s}  prec={prec:.2f}  recall={rec:.2f}")
print("\nOverall accuracy:", round(report['accuracy'] * 100, 2), "%")
