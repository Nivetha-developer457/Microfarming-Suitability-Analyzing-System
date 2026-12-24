"""
Train CNN Model from Local Dataset
===================================
Trains a 5-layer CNN on the tomato disease dataset with all 10 classes.
"""
import os
import numpy as np
from pathlib import Path
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.preprocessing.image import ImageDataGenerator

# Configuration
DATASET_PATH = r'C:\Users\HP\Downloads\tomatoleaf\tomato'
OUTPUT_MODEL = os.path.join(os.path.dirname(__file__), 'dataset', 'tomato_full_model.keras')
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 50

def get_class_names():
    """Get class names from dataset structure"""
    train_path = os.path.join(DATASET_PATH, 'train')
    if not os.path.exists(train_path):
        print(f"❌ Train path not found: {train_path}")
        return []
    
    classes = sorted([d for d in os.listdir(train_path) if os.path.isdir(os.path.join(train_path, d))])
    print(f"Found {len(classes)} classes:")
    for i, cls in enumerate(classes):
        print(f"  {i+1}. {cls}")
    return classes

def create_model(num_classes):
    """Create a 5-layer CNN matching Colab architecture"""
    model = keras.Sequential([
        layers.Input(shape=(224, 224, 3)),
        
        # Block 1
        layers.Conv2D(32, 3, activation='relu', padding='same'),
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
        layers.Dropout(0.5),
        layers.Dense(256, activation='relu'),
        layers.Dropout(0.5),
        layers.Dense(num_classes, activation='softmax')
    ])
    
    return model

def train():
    """Train the model"""
    print("🔷 Training CNN Model")
    print(f"Dataset path: {DATASET_PATH}")
    
    # Get classes
    classes = get_class_names()
    if not classes:
        print("❌ No classes found!")
        return
    
    num_classes = len(classes)
    print(f"\n✅ Found {num_classes} disease classes")
    
    # Create model
    print("\n🔷 Creating model...")
    model = create_model(num_classes)
    print(f"   Trainable parameters: {model.count_params():,}")
    
    # Compile
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.001),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    # Data augmentation
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        horizontal_flip=True,
        zoom_range=0.2,
        fill_mode='nearest'
    )
    
    val_datagen = ImageDataGenerator(rescale=1./255)
    
    # Load data
    print("\n🔷 Loading training data...")
    train_generator = train_datagen.flow_from_directory(
        os.path.join(DATASET_PATH, 'train'),
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical'
    )
    
    print("🔷 Loading validation data...")
    val_generator = val_datagen.flow_from_directory(
        os.path.join(DATASET_PATH, 'val'),
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical'
    )
    
    # Callbacks
    callbacks = [
        keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=5,
            restore_best_weights=True,
            verbose=1
        ),
        keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=3,
            min_lr=1e-7,
            verbose=1
        )
    ]
    
    # Train
    print("\n🔷 Training...")
    history = model.fit(
        train_generator,
        validation_data=val_generator,
        epochs=EPOCHS,
        callbacks=callbacks,
        verbose=1
    )
    
    # Save
    os.makedirs(os.path.dirname(OUTPUT_MODEL), exist_ok=True)
    print(f"\n🔷 Saving model to: {OUTPUT_MODEL}")
    model.save(OUTPUT_MODEL)
    
    # Verify
    loaded = keras.models.load_model(OUTPUT_MODEL)
    print(f"\n✅ Model saved successfully!")
    print(f"   Input shape: {loaded.input_shape}")
    print(f"   Output shape: {loaded.output_shape}")
    print(f"   Parameters: {loaded.count_params():,}")
    
    # Save training history
    print("\n🔷 Training Summary:")
    print(f"   Best validation accuracy: {max(history.history['val_accuracy']):.4f}")
    print(f"   Final training accuracy: {history.history['accuracy'][-1]:.4f}")
    print(f"   Epochs trained: {len(history.history['accuracy'])}")

if __name__ == '__main__':
    print("TensorFlow version:", tf.__version__)
    print("Keras version:", keras.__version__)
    print()
    train()
