"""
Quick Model Training Script
============================
Creates a minimal CNN model for testing that can be replaced with the Colab model later.
This ensures the backend can run while we recover the trained model.
"""
import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

def create_quick_cnn_model():
    """Create a simple CNN matching the Colab model input/output"""
    model = keras.Sequential([
        layers.Input(shape=(224, 224, 3)),
        
        # First block
        layers.Conv2D(32, 3, activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D(2),
        
        # Second block
        layers.Conv2D(64, 3, activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D(2),
        
        # Third block
        layers.Conv2D(128, 3, activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D(2),
        
        # Fourth block
        layers.Conv2D(256, 3, activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D(2),
        
        # Classification head
        layers.GlobalAveragePooling2D(),
        layers.Dense(512, activation='relu'),
        layers.Dropout(0.5),
        layers.Dense(10, activation='softmax')  # 10 tomato disease classes
    ])
    
    return model

def save_model():
    """Create and save a placeholder model"""
    print("Creating quick CNN model...")
    model = create_quick_cnn_model()
    
    # Compile (not needed for inference but good practice)
    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    
    # Save to dataset folder
    output_path = os.path.join(
        os.path.dirname(__file__),
        'dataset',
        'tomato_full_model.keras'
    )
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    print(f"Saving model to: {output_path}")
    model.save(output_path)
    
    # Verify
    loaded = keras.models.load_model(output_path)
    print(f"[OK] Model saved successfully!")
    print(f"   Input shape: {loaded.input_shape}")
    print(f"   Output shape: {loaded.output_shape}")
    print(f"   Parameters: {loaded.count_params():,}")

if __name__ == '__main__':
    print("TensorFlow version:", tf.__version__)
    print("Keras version:", keras.__version__)
    save_model()
