import os
import io
import json
import warnings
import tensorflow as tf
from tensorflow.keras import layers
from tensorflow.keras.models import Sequential
import matplotlib.pyplot as plt

warnings.filterwarnings('ignore')

# Configuration
_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(os.path.dirname(_DIR), 'dataset', 'disease_images')
MODEL_PATH = os.path.join(_DIR, 'plant_cnn_model.keras')
CLASSES_PATH = os.path.join(_DIR, 'plant_cnn_classes.json')

img_width = 180
img_height = 180
batch_size = 32
epochs = 25

def train_model():
    print(f"Loading dataset from: {DATASET_DIR}")
    if not os.path.exists(DATASET_DIR):
        print("Dataset directory not found!")
        return

    # User's provided code adapted for local directory structure (80/20 split)
    train_data = tf.keras.utils.image_dataset_from_directory(
        DATASET_DIR,
        validation_split=0.2,
        subset="training",
        seed=123,
        image_size=(img_width, img_height),
        batch_size=batch_size,
    )

    val_data = tf.keras.utils.image_dataset_from_directory(
        DATASET_DIR,
        validation_split=0.2,
        subset="validation",
        seed=123,
        image_size=(img_width, img_height),
        batch_size=batch_size,
    )

    data_cat = train_data.class_names
    print(f"Found {len(data_cat)} classes.")

    # Save class names for inference later
    with open(CLASSES_PATH, 'w') as f:
        json.dump(data_cat, f)

    # User's model architecture
    model = Sequential([
        layers.Rescaling(1./255, input_shape=(img_height, img_width, 3)),
        layers.Conv2D(16, 3, padding='same', activation='relu'),
        layers.MaxPooling2D(),
        layers.Conv2D(32, 3, padding='same', activation='relu'),
        layers.MaxPooling2D(),
        layers.Conv2D(64, 3, padding='same', activation='relu'),
        layers.MaxPooling2D(),
        layers.Flatten(),
        layers.Dropout(0.2),
        layers.Dense(128, activation='relu'),
        layers.Dense(units=len(data_cat))
    ])

    model.compile(
        optimizer='adam',
        loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True),
        metrics=['accuracy']
    )

    model.summary()

    print("Starting training...")
    history = model.fit(
        train_data,
        validation_data=val_data,
        epochs=epochs,
        verbose=1
    )

    # Save the model using new Keras format
    model.save(MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")
    print(f"Class mapping saved to {CLASSES_PATH}")

if __name__ == "__main__":
    train_model()
