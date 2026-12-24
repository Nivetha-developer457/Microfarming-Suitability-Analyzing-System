#!/usr/bin/env python3
"""Check if model file exists"""
import os
from pathlib import Path

backend_dir = r'd:\Nivetha\Mini Project  2\MP-2\backend'
colab_model_path = os.path.join(backend_dir, 'dataset', 'tomato_full_model.keras')
local_model_path = os.path.join(backend_dir, 'ai', 'plant_cnn_model.keras')

print("="*80)
print("🔍 MODEL FILE CHECK")
print("="*80)

print(f"\n1. COLAB MODEL:")
print(f"   Path: {colab_model_path}")
print(f"   Exists: {'✅ YES' if Path(colab_model_path).exists() else '❌ NO'}")
if Path(colab_model_path).exists():
    size_mb = Path(colab_model_path).stat().st_size / (1024*1024)
    print(f"   Size: {size_mb:.2f} MB")

print(f"\n2. LOCAL MODEL:")
print(f"   Path: {local_model_path}")
print(f"   Exists: {'✅ YES' if Path(local_model_path).exists() else '❌ NO'}")
if Path(local_model_path).exists():
    size_mb = Path(local_model_path).stat().st_size / (1024*1024)
    print(f"   Size: {size_mb:.2f} MB")

print(f"\n3. CLASSES FILE:")
classes_path = os.path.join(backend_dir, 'ai', 'plant_cnn_classes.json')
print(f"   Path: {classes_path}")
print(f"   Exists: {'✅ YES' if Path(classes_path).exists() else '❌ NO'}")

print(f"\n{'='*80}\n")
