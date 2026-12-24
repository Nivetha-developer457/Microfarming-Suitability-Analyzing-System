"""
Space Image Validation using Keras CNN Model
=============================================
Validates whether an uploaded image is a valid growing space (room, balcony, terrace)
and rejects images containing humans, pets, objects, or close-up plant photos.

Uses trained Keras model for robust space detection.
"""
import os
import io
import numpy as np
from PIL import Image

try:
    import tensorflow as tf
except ImportError:
    tf = None

_DIR = os.path.dirname(os.path.abspath(__file__))
# Use trained model from dataset folder
DATASET_DIR = os.path.join(os.path.dirname(_DIR), 'dataset')
MODEL_PATH = os.path.join(DATASET_DIR, 'space_analysis_model.keras')

# Model globals
_model = None
_model_input_size = (224, 224)
_class_labels = ['invalid_space', 'valid_space']

# Validation threshold - model outputs 0.0-1.0
# Higher values = model more confident it's a valid space
VALIDATION_THRESHOLD = 0.50

def load_space_validator_model():
    """Load the trained space validation Keras model"""
    global _model, _model_input_size
    
    if tf is None:
        print("[Space Validator] TensorFlow is not installed. Cannot load model.")
        return False
    
    if _model is not None:
        return True
    
    try:
        if not os.path.exists(MODEL_PATH):
            print(f"[Space Validator] Model file not found at: {MODEL_PATH}")
            return False
        
        print(f"[Space Validator] Loading space validation model from: {MODEL_PATH}")
        _model = tf.keras.models.load_model(MODEL_PATH, compile=False)
        
        # Get model input size
        if hasattr(_model, 'input_shape'):
            input_shape = _model.input_shape
            if isinstance(input_shape, list):
                input_shape = input_shape[0]
            if len(input_shape) >= 3:
                _model_input_size = (input_shape[1], input_shape[2])
        
        print(f"[Space Validator] Model loaded successfully. Input size: {_model_input_size}")
        return True
        
    except Exception as e:
        print(f"[Space Validator] Failed to load model: {e}")
        import traceback
        traceback.print_exc()
        return False


def validate_space_image(image_bytes: bytes) -> dict:
    """
    Validates if the uploaded image is a valid growing space using the trained model.
    
    Args:
        image_bytes: Raw image bytes
        
    Returns:
        dict with keys:
            - is_valid (bool): True if valid space, False if rejected
            - confidence (float): Model confidence score (0-100)
            - rejection_reason (str): Reason for rejection if is_valid=False
            - validation_method (str): 'keras_model'
    """
    # Load model if not already loaded
    if _model is None:
        if not load_space_validator_model():
            # If model fails to load, accept by default to not block uploads
            return {
                'is_valid': True,
                'confidence': 50.0,
                'rejection_reason': None,
                'validation_method': 'model_unavailable'
            }
    
    try:
        # Load and preprocess image
        pil_img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        pil_img_resized = pil_img.resize(_model_input_size, Image.Resampling.LANCZOS)
        
        # Normalize to [0, 1] range
        img_array = np.array(pil_img_resized, dtype=np.float32) / 255.0
        img_batch = np.expand_dims(img_array, axis=0)
        
        # Get prediction
        predictions = _model.predict(img_batch, verbose=0)
        pred_value = float(predictions[0][0])
        
        # Model output: 0 = invalid space, 1 = valid space
        valid_confidence = pred_value * 100
        
        print(f"[Space Validator] Prediction: {pred_value:.4f}, Confidence: {valid_confidence:.2f}%, Threshold: {VALIDATION_THRESHOLD*100}%")
        
        if pred_value >= VALIDATION_THRESHOLD:
            return {
                'is_valid': True,
                'confidence': round(valid_confidence, 2),
                'rejection_reason': None,
                'validation_method': 'keras_model',
                'raw_prediction': round(pred_value, 4)
            }
        else:
            invalid_confidence = (1.0 - pred_value) * 100
            return {
                'is_valid': False,
                'confidence': round(invalid_confidence, 2),
                'rejection_reason': f'Image does not appear to be a valid growing space. Please upload a photo of your balcony, terrace, room, garden, or outdoor growing area.',
                'validation_method': 'keras_model',
                'raw_prediction': round(pred_value, 4)
            }
    
    except Exception as e:
        print(f"[Space Validator] Prediction error: {e}")
        import traceback
        traceback.print_exc()
        # On error, accept image
        return {
            'is_valid': True,
            'confidence': 0.0,
            'rejection_reason': None,
            'validation_method': 'error_fallback'
        }


def get_validator_info() -> dict:
    """Returns validator model information"""
    return {
        'model_loaded': _model is not None,
        'model_path': MODEL_PATH,
        'model_exists': os.path.exists(MODEL_PATH),
        'input_size': _model_input_size,
        'validation_threshold': VALIDATION_THRESHOLD,
        'threshold_percentage': f"{VALIDATION_THRESHOLD * 100}%",
        'validation_method': 'keras_model',
        'tensorflow_available': tf is not None,
        'model_architecture': 'Trained CNN for space validation'
    }


# Auto-load model on module import
load_space_validator_model()
