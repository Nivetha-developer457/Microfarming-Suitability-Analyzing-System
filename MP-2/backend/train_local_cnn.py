"""
Fast CNN Training on Local Dataset
===================================
Train on the dataset already in Downloads/tomatoleaf/tomato
Saves trained model to backend/dataset/tomato_full_model.keras
"""
import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from PIL import Image
import random

print(f"TensorFlow: {tf.__version__}")

# Define dataset paths
DATASET_ROOT = r'C:\Users\HP\Downloads\tomatoleaf\tomato'
TRAIN_DIR = os.path.join(DATASET_ROOT, 'train')
VAL_DIR = os.path.join(DATASET_ROOT, 'val')
OUTPUT_MODEL = os.path.join(os.path.dirname(__file__), 'dataset', 'tomato_full_model.keras')

# Image parameters
IMG_SIZE = 224
BATCH_SIZE = 32
EPOCHS = 20

# Get class names from training directory
CLASS_NAMES = sorted([d for d in os.listdir(TRAIN_DIR) if os.path.isdir(os.path.join(TRAIN_DIR, d))])
NUM_CLASSES = len(CLASS_NAMES)

print(f"\nDataset found at: {DATASET_ROOT}")
print(f"Classes: {NUM_CLASSES}")
for i, cls in enumerate(CLASS_NAMES):
    print(f"  {i+1}. {cls}")

# Count samples
train_count = sum(len(os.listdir(os.path.join(TRAIN_DIR, cls))) for cls in CLASS_NAMES)
val_count = sum(len(os.listdir(os.path.join(VAL_DIR, cls))) for cls in CLASS_NAMES if os.path.exists(os.path.join(VAL_DIR, cls)))

print(f"\nTraining samples: {train_count}")
print(f"Validation samples: {val_count}")

# Create data generators with augmentation
train_datagen = keras.preprocessing.image.ImageDataGenerator(
    rescale=1./255,
    rotation_range=30,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True,
    fill_mode='nearest'
)

val_datagen = keras.preprocessing.image.ImageDataGenerator(rescale=1./255)

# Load data
print("\nLoading training data...")
train_generator = train_datagen.flow_from_directory(
    TRAIN_DIR,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=True
)

print("Loading validation data...")
val_generator = val_datagen.flow_from_directory(
    VAL_DIR,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    shuffle=False
)

# Build model - same architecture as training
print("\nBuilding CNN model...")
model = keras.Sequential([
    # Block 1
    layers.Conv2D(32, 3, activation='relu', padding='same', input_shape=(IMG_SIZE, IMG_SIZE, 3)),
    layers.BatchNormalization(),
    layers.Conv2D(32, 3, activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D(2),
    layers.Dropout(0.25),
    
    # Block 2
    layers.Conv2D(64, 3, activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.Conv2D(64, 3, activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D(2),
    layers.Dropout(0.25),
    
    # Block 3
    layers.Conv2D(128, 3, activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.Conv2D(128, 3, activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D(2),
    layers.Dropout(0.25),
    
    # Block 4
    layers.Conv2D(256, 3, activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.Conv2D(256, 3, activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D(2),
    layers.Dropout(0.25),
    
    # Classification head
    layers.GlobalAveragePooling2D(),
    layers.Dense(512, activation='relu'),
    layers.BatchNormalization(),
    layers.Dropout(0.5),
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

print(f"\nModel summary:")
print(f"  Input shape: (224, 224, 3)")
print(f"  Output classes: {NUM_CLASSES}")
print(f"  Total parameters: {model.count_params():,}")

# Train with early stopping
print("\nTraining model (this may take 5-10 minutes)...")
history = model.fit(
    train_generator,
    validation_data=val_generator,
    epochs=EPOCHS,
    callbacks=[
        keras.callbacks.EarlyStopping(monitor='val_accuracy', patience=5, restore_best_weights=True),
        keras.callbacks.ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=3, min_lr=1e-7),
    ]
)

# Save model
print(f"\nSaving model to: {OUTPUT_MODEL}")
os.makedirs(os.path.dirname(OUTPUT_MODEL), exist_ok=True)
model.save(OUTPUT_MODEL)

# Verify
print("\nVerifying saved model...")
loaded = keras.models.load_model(OUTPUT_MODEL)
print(f"[OK] Trained model loaded successfully!")
print(f"  Input shape: {loaded.input_shape}")
print(f"  Output shape: {loaded.output_shape}")
print(f"  Parameters: {loaded.count_params():,}")

# Get metrics
final_train_acc = history.history['accuracy'][-1]
final_val_acc = history.history['val_accuracy'][-1]
print(f"\nTraining Results:")
print(f"  Final training accuracy: {final_train_acc*100:.2f}%")
print(f"  Final validation accuracy: {final_val_acc*100:.2f}%")
print(f"\nModel ready at: {OUTPUT_MODEL}")
