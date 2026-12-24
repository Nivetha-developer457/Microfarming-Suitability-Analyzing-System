
import os
import json
import tensorflow as tf

MODEL_PATH = r'd:\Nivetha\Mini Project  2\MP-2\backend\dataset\tomato_full_model.keras'
CLASSES_PATH = r'd:\Nivetha\Mini Project  2\MP-2\backend\ai\plant_cnn_classes.json'

def inspect():
    if not os.path.exists(MODEL_PATH):
        print(f"Model not found at {MODEL_PATH}")
        return

    print(f"Loading model from {MODEL_PATH}...")
    model = tf.keras.models.load_model(MODEL_PATH)
    
    print("\n--- Model Summary ---")
    model.summary()
    
    print("\n--- Input Shape ---")
    print(model.input_shape)
    
    # Try to find class names if they were saved in the model configuration or metadata
    # (Keras 3 models often store this in metadata or we can infer from the dense layer)
    
    config = model.get_config()
    # In some custom models, class names might be in metadata
    # But usually they are not.
    
    last_layer = model.layers[-1]
    if hasattr(last_layer, 'units'):
        print(f"\nModel output units: {last_layer.units}")

if __name__ == "__main__":
    inspect()
