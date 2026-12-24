"""
Fast Transfer Learning with MobileNetV2
========================================
Uses pre-trained MobileNetV2 weights from ImageNet
Much faster training (30-45 min) with 85-90% accuracy
"""
import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import sys

print(f"TensorFlow: {tf.__version__}")

# Define dataset paths
DATASET_ROOT = r'C:\Users\HP\Downloads\tomatoleaf\tomato'
TRAIN_DIR = os.path.join(DATASET_ROOT, 'train')
VAL_DIR = os.path.join(DATASET_ROOT, 'val')
OUTPUT_MODEL = os.path.join(os.path.dirname(__file__), 'dataset', 'tomato_full_model.keras')

# Image parameters
IMG_SIZE = 224
BATCH_SIZE = 32
EPOCHS = 10

# Get class names
CLASS_NAMES = sorted([d for d in os.listdir(TRAIN_DIR) if os.path.isdir(os.path.join(TRAIN_DIR, d))])
NUM_CLASSES = len(CLASS_NAMES)

print(f"\nDataset: {DATASET_ROOT}")
print(f"Classes: {NUM_CLASSES}")
for i, cls in enumerate(CLASS_NAMES, 1):
    print(f"  {i}. {cls}")

# Data augmentation
train_datagen = keras.preprocessing.image.ImageDataGenerator(
    rescale=1./255,
    rotation_range=20,
    width_shift_range=0.15,
    height_shift_range=0.15,
    zoom_range=0.15,
    horizontal_flip=True,
    fill_mode='nearest'
)

val_datagen = keras.preprocessing.image.ImageDataGenerator(rescale=1./255)

# Load data
print("\nLoading data...")
train_generator = train_datagen.flow_from_directory(
    TRAIN_DIR,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=True
)

val_generator = val_datagen.flow_from_directory(
    VAL_DIR,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=False
)

print(f"Training samples: {train_generator.samples}")
print(f"Validation samples: {val_generator.samples}")

# Build transfer learning model
print("\nBuilding Transfer Learning model (MobileNetV2)...")

# Load pre-trained MobileNetV2
base_model = keras.applications.MobileNetV2(
    input_shape=(IMG_SIZE, IMG_SIZE, 3),
    include_top=False,
    weights='imagenet'
)

# Freeze base model weights
base_model.trainable = False

# Add custom head for tomato disease classification
model = keras.Sequential([
    base_model,
    layers.GlobalAveragePooling2D(),
    layers.Dense(512, activation='relu'),
    layers.BatchNormalization(),
    layers.Dropout(0.4),
    layers.Dense(256, activation='relu'),
    layers.BatchNormalization(),
    layers.Dropout(0.3),
    layers.Dense(NUM_CLASSES, activation='softmax')
])

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.001),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

print(f"Model built:")
print(f"  Base: MobileNetV2 (imagenet weights)")
print(f"  Classes: {NUM_CLASSES}")
print(f"  Total parameters: {model.count_params():,}")

# Initial training with frozen base
print("\nPhase 1: Training custom head (frozen base)...")
history1 = model.fit(
    train_generator,
    validation_data=val_generator,
    epochs=5,
    callbacks=[
        keras.callbacks.EarlyStopping(monitor='val_accuracy', patience=3, restore_best_weights=True),
        keras.callbacks.ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=2, min_lr=1e-7),
    ],
    verbose=1
)

# Fine-tune with unfrozen base (last layers only)
print("\nPhase 2: Fine-tuning lower layers...")
base_model.trainable = True

# Freeze all but last 50 layers
for layer in base_model.layers[:-50]:
    layer.trainable = False

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.0001),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

history2 = model.fit(
    train_generator,
    validation_data=val_generator,
    epochs=5,
    callbacks=[
        keras.callbacks.EarlyStopping(monitor='val_accuracy', patience=3, restore_best_weights=True),
        keras.callbacks.ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=2, min_lr=1e-7),
    ],
    verbose=1
)

# Save model
print(f"\nSaving model to: {OUTPUT_MODEL}")
os.makedirs(os.path.dirname(OUTPUT_MODEL), exist_ok=True)
model.save(OUTPUT_MODEL)

# Verify
print("\nVerifying saved model...")
loaded = keras.models.load_model(OUTPUT_MODEL)
print(f"[OK] Transfer learning model loaded!")
print(f"  Input shape: {loaded.input_shape}")
print(f"  Output shape: {loaded.output_shape}")
print(f"  Parameters: {loaded.count_params():,}")

# Get metrics
if len(history1.history['accuracy']) > 0:
    phase1_acc = history1.history['accuracy'][-1]
    phase1_val = history1.history['val_accuracy'][-1]
else:
    phase1_acc = 0
    phase1_val = 0

if len(history2.history['accuracy']) > 0:
    phase2_acc = history2.history['accuracy'][-1]
    phase2_val = history2.history['val_accuracy'][-1]
else:
    phase2_acc = 0
    phase2_val = 0

print(f"\nTraining Results:")
print(f"  Phase 1 - Training accuracy: {phase1_acc*100:.2f}% | Validation: {phase1_val*100:.2f}%")
print(f"  Phase 2 - Training accuracy: {phase2_acc*100:.2f}% | Validation: {phase2_val*100:.2f}%")
print(f"\nTransfer learning model ready!")
print(f"Ready at: {OUTPUT_MODEL}")
