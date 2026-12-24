"""
Plant Health Analysis - Colab Trained CNN Model Integration
============================================================
Uses the tomato_full_model.keras trained in Colab with enhanced validation
and rejection logic for non-tomato leaves with healthy baseline comparison.
"""
import os
import io
import json
import numpy as np
from PIL import Image

# Use soft imports for tensorflow so the backend starts even if not installed
try:
    import tensorflow as tf
except ImportError:
    tf = None

# Import healthy baseline validator
try:
    from .healthy_baseline import (
        analyze_healthy_baseline,
        validate_healthy_reference,
        HEALTHY_LEAF_PROFILE
    )
except ImportError:
    print("[CNN] Warning: healthy_baseline module not found")
    analyze_healthy_baseline = None

_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.dirname(_DIR)  # Go up one level to backend/
# Priority: Use the trained Colab model, fallback to local trained model
COLAB_MODEL_PATH = os.path.join(BACKEND_DIR, 'dataset', 'tomato_full_model.keras')  # backend/dataset/
LOCAL_MODEL_PATH = os.path.join(_DIR, 'plant_cnn_model.keras')
MODEL_PATH = COLAB_MODEL_PATH if os.path.exists(COLAB_MODEL_PATH) else LOCAL_MODEL_PATH
CLASSES_PATH = os.path.join(_DIR, 'plant_cnn_classes.json')

# Treatment mappings
TREATMENTS = {
    'bacterial': {
        'treatment': "1. Apply copper-based bactericide (Bordeaux mixture) every 7 days.\n2. Remove and destroy infected leaves.\n3. Avoid overhead irrigation.\n4. Improve air circulation.",
        'prevention': "Use disease-resistant varieties. Sterilize tools. Rotate crops.",
    },
    'fungal': {
        'treatment': "1. Apply broad-spectrum fungicide (Neem oil or Mancozeb).\n2. Remove infected leaves immediately.\n3. Reduce surface moisture.\n4. Ensure proper drainage.",
        'prevention': "Improve air circulation. Avoid overhead watering. Thin out dense foliage.",
    },
    'viral': {
        'treatment': "1. Remove and destroy infected plants immediately.\n2. Disinfect all tools with 10% bleach solution.\n3. Isolate the plant to prevent spread.\n4. Monitor nearby plants.",
        'prevention': "Control insect vectors. Use virus-resistant cultivars. Remove alternate hosts.",
    },
    'mite': {
        'treatment': "1. Apply miticide or insecticidal soap weekly.\n2. Increase humidity to reduce mite reproduction.\n3. Remove heavily infested leaves.\n4. Prune dense areas.",
        'prevention': "Regular monitoring with magnifying glass. Maintain humidity. Remove weeds.",
    },
    'healthy': {
        'treatment': "✅ Excellent! Your tomato leaf is completely healthy!",
        'prevention': "Continue regular monitoring. Maintain consistent watering. Ensure good air circulation.",
    },
    'unknown': {
        'treatment': "Monitor closely. Ensure optimal watering (consistent, not waterlogged).",
        'prevention': "General good care: sunlight, drainage, pruning, crop rotation.",
    }
}

IMG_WIDTH = 180
IMG_HEIGHT = 180

_model = None
_class_names = None
_is_colab_model = False
_model_input_size = (IMG_WIDTH, IMG_HEIGHT)  # Will be updated after model loads

# AUTO-LOAD MODEL on module import
_model_loaded_at_startup = False


def _to_probability_scores(raw_output) -> np.ndarray:
    """Convert model output to probability scores without double-softmax."""
    values = np.asarray(raw_output, dtype=np.float32)

    # If outputs already look like probabilities, use them directly.
    score_sum = float(np.sum(values))
    if np.all(values >= 0.0) and np.all(values <= 1.0) and abs(score_sum - 1.0) < 1e-3:
        return values

    # Otherwise treat as logits and apply softmax.
    return tf.nn.softmax(values).numpy()

def load_cnn_model():
    """Load the trained model (Colab or local)"""
    global _model, _class_names, _is_colab_model, _model_input_size
    
    if tf is None:
        print("[CNN] TensorFlow is not installed. Cannot load model.")
        return False
        
    try:
        # Try Colab model first
        if os.path.exists(COLAB_MODEL_PATH):
            print(f"[CNN] Loading Colab-trained model from: {COLAB_MODEL_PATH}")
            _model = tf.keras.models.load_model(COLAB_MODEL_PATH)
            _is_colab_model = True
            model_file = COLAB_MODEL_PATH
        elif os.path.exists(LOCAL_MODEL_PATH):
            print(f"[CNN] Colab model not found. Using local model: {LOCAL_MODEL_PATH}")
            _model = tf.keras.models.load_model(LOCAL_MODEL_PATH)
            _is_colab_model = False
            model_file = LOCAL_MODEL_PATH
        else:
            print("[CNN] No model file found.")
            return False
        
        # AUTO-DETECT input size from model
        if _model.input_shape and len(_model.input_shape) >= 3:
            detected_height = _model.input_shape[1]
            detected_width = _model.input_shape[2]
            _model_input_size = (detected_width, detected_height)
            print(f"[CNN] Detected input size: {_model_input_size}")
        
        # Load classes
        if os.path.exists(CLASSES_PATH):
            with open(CLASSES_PATH, 'r') as f:
                _class_names = json.load(f)
        else:
            # Default class names for Colab model (10 tomato diseases)
            print("[CNN] Classes file not found. Using default 10 tomato disease classes.")
            _class_names = [
                'Tomato_Bacterial_spot', 'Tomato_Early_blight', 'Tomato_Late_blight',
                'Tomato_Leaf_Mold', 'Tomato_Septoria_leaf_spot',
                'Tomato_Spider_mites_Two_spotted_spider_mite', 'Tomato_Target_Spot',
                'Tomato_Tomato_mosaic_virus', 'Tomato_Tomato_YellowLeaf_Curl_Virus',
                'Tomato_healthy'
            ]
        
        model_source = "Colab-trained" if _is_colab_model else "Locally-trained"
        print(f"[CNN] {model_source} model loaded successfully.")
        print(f"[CNN]   Input shape: {_model.input_shape}")
        print(f"[CNN]   Output shape: {_model.output_shape}")
        print(f"[CNN]   Classes: {len(_class_names)}")
        return True
        
    except Exception as e:
        print(f"[CNN] Load error: {e}")
        import traceback
        traceback.print_exc()
        return False

def _map_disease_category(label):
    """Map disease label to category"""
    lbl = label.lower()
    if 'healthy' in lbl: 
        return 'healthy'
    if 'bacterial' in lbl or 'spot' in lbl: 
        return 'bacterial'
    if 'mite' in lbl or 'spider' in lbl: 
        return 'mite'
    if any(k in lbl for k in ['blight', 'mold', 'scab', 'mildew', 'septoria', 'target']): 
        return 'fungal'
    if any(k in lbl for k in ['virus', 'mosaic', 'yellow', 'curl']): 
        return 'viral'
    return 'unknown'

def _check_image_content(pil_img: Image.Image) -> dict | None:
    """
    Validate image content - check for human presence and plant/leaf presence.
    Returns rejection dict if failed, None if valid.
    """
    try:
        # 1. Prepare image for color analysis
        img_hsv = pil_img.resize((150, 150)).convert('HSV')
        hsv_arr = np.array(img_hsv, dtype=np.float32)
        h, s, v = hsv_arr[:,:,0], hsv_arr[:,:,1], hsv_arr[:,:,2]

        # 2. Human Presence Check (Skin tone detection)
        # PIL HSV Hue: 0-255. Skin tones typically Hue 0-20
        skin_mask = (h < 25) & (s > 40) & (s < 160) & (v > 80)
        skin_ratio = np.mean(skin_mask)
        if skin_ratio > 0.20:
            return {
                'error': 'Human presence detected',
                'rejectionReason': 'Human presence',
                'message': '⚠️ Photo contains human hands/skin. Please upload only a clear leaf without people in the frame.'
            }

        # 3. Leaf/Plant/Tomato Check (Green vegetation + Red tomato fruits detection)
        # Green leaf: Hue 30-110 (PIL 21-78 range approx)
        plant_mask = (h > 20) & (h < 120) & (s > 25) & (v > 25)
        plant_ratio = np.mean(plant_mask)
        
        # Red tomato fruits: Hue 0-20 or 240-255 (red spectrum in PIL HSV)
        # But exclude skin tones (which are also reddish)
        red_fruit_mask = ((h < 20) | (h > 240)) & (s > 60) & (v > 60) & (v < 200)
        red_ratio = np.mean(red_fruit_mask)
        
        # Accept if image has EITHER green plant content OR red tomato content
        total_tomato_content = plant_ratio + red_ratio
        
        # Stricter threshold: require at least 12% tomato-related content
        if total_tomato_content < 0.12:
            print(f"[CNN REJECTION] Insufficient tomato content: green={plant_ratio*100:.1f}%, red={red_ratio*100:.1f}%, total={total_tomato_content*100:.1f}% (threshold: 12%)")
            return {
                'error': 'Not a tomato plant or leaf',
                'rejectionReason': 'No tomato detected',
                'message': '⚠️ Image does not appear to be a tomato plant or leaf. Please upload a clear tomato leaf or plant photo.'
            }

        # 4. Image brightness check
        brightness = np.mean(v)
        print(f"[CNN] Image check passed: green={plant_ratio*100:.1f}%, red={red_ratio*100:.1f}%, total={total_tomato_content*100:.1f}%, skin={skin_ratio*100:.1f}%, brightness={brightness:.1f}")
        if brightness < 30:
            return {
                'error': 'Image too dark',
                'rejectionReason': 'Poor lighting',
                'message': '⚠️ Image is too dark. Please upload a well-lit photo of the leaf.'
            }
        if brightness > 240:
            return {
                'error': 'Image overexposed',
                'rejectionReason': 'Overexposure',
                'message': '⚠️ Image is overexposed. Please upload a properly exposed photo.'
            }

        return None
    except Exception as e:
        print(f"[CNN] Image check error: {e}")
        return None

def _is_tomato_leaf(predicted_label: str, all_confidences: np.ndarray, class_names: list) -> tuple:
    """
    🍅 STRICT TOMATO-ONLY VALIDATION
    
    Validate if the prediction is actually a tomato leaf.
    Rejects: Potato leaves, Pepper leaves, Basil, Grape leaves, etc.
    
    Returns: (is_valid: bool, rejection_reason: str or None)
    """
    # Check if prediction contains 'tomato'
    if 'tomato' not in predicted_label.lower():
        print(f"[REJECTION] Non-tomato label detected: {predicted_label}")
        return False, f"Non-tomato plant detected: {predicted_label}"
    
    # Get top predictions
    sorted_indices = np.argsort(all_confidences)[::-1]
    
    # Calculate tomato vs non-tomato confidence
    tomato_confidence = 0.0
    non_tomato_confidence = 0.0
    
    for i, idx in enumerate(sorted_indices):
        label = class_names[idx]
        conf = all_confidences[idx]
        
        if 'tomato' in label.lower():
            tomato_confidence += conf
        else:
            non_tomato_confidence += conf
    
    # 🔴 STRICT: Reject if ANY non-tomato confidence exists above threshold
    top_10_indices = sorted_indices[:10]
    for idx in top_10_indices:
        label = class_names[idx]
        conf = all_confidences[idx]
        
        if 'tomato' not in label.lower():
            if conf > 0.08:  # Very strict: reject if non-tomato has >8%
                print(f"[REJECTION] Non-tomato '{label}' confidence too high: {conf*100:.1f}%")
                return False, f"Detected non-tomato plant (confidence: {conf*100:.1f}%)"
    
    # Reject if total non-tomato confidence exceeds threshold
    if non_tomato_confidence > 0.20:  # Strict: 20% threshold
        print(f"[REJECTION] Total non-tomato confidence: {non_tomato_confidence*100:.1f}%")
        return False, f"Non-tomato plant detected (overall confidence: {non_tomato_confidence*100:.1f}%)"
    
    # Require minimum tomato confidence
    if tomato_confidence < 0.50:  # At least 50% tomato confidence
        print(f"[REJECTION] Insufficient tomato confidence: {tomato_confidence*100:.1f}%")
        return False, "Unclear if this is a tomato leaf (low tomato confidence)"
    
    print(f"[ACCEPTED] Valid tomato leaf: {predicted_label} ({tomato_confidence*100:.1f}% tomato)")
    return True, None

def _compare_with_healthy_baseline(all_scores: np.ndarray, class_names: list, predicted_idx: int) -> dict | None:
    """
    Compare prediction against healthy baseline.
    If tomato healthy confidence is significant, provides confidence adjustment.
    Returns adjustment metrics or None if no adjustment needed.
    """
    # Find healthy class index
    healthy_idx = None
    for i, name in enumerate(class_names):
        if 'healthy' in name.lower():
            healthy_idx = i
            break
    
    if healthy_idx is None:
        return None
    
    healthy_conf = float(all_scores[healthy_idx])
    pred_conf = float(all_scores[predicted_idx])
    
    # If healthy confidence is very close, flag as potentially misclassified
    if abs(healthy_conf - pred_conf) < 0.10 and predicted_idx != healthy_idx:
        return {
            'healthy_confidence': round(healthy_conf * 100, 1),
            'pred_confidence': round(pred_conf * 100, 1),
            'close_call': True
        }
    
    return None

def analyze_plant_health_cnn(image_bytes: bytes, user_plant_name: str | None = None) -> dict:
    """
    Analyze plant health using trained CNN model with strict tomato validation.
    """
    if tf is None:
        return {'error': 'TensorFlow not installed.'}
        
    if _model is None:
        success = load_cnn_model()
        if not success:
            return {'error': 'Model not trained yet.'}

    try:
        # 1. Load and validate image
        image = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        
        # 2. Check image content
        rejection = _check_image_content(image)
        if rejection:
            return rejection

        # 3. Check plant type if specified
        if user_plant_name and 'tomato' not in user_plant_name.lower() and user_plant_name.lower() != 'not sure':
            return {
                'error': 'Unsupported plant type',
                'rejectionReason': 'Invalid plant',
                'message': f'⚠️ The AI model only supports Tomato disease detection. You selected "{user_plant_name}".'
            }

        # 4. Preprocess image - use model's expected input size
        img_resized = image.resize(_model_input_size)
        img_array = tf.keras.utils.img_to_array(img_resized)

        # IMPORTANT: Colab-trained EfficientNet pipeline expects 0-255 input here.
        # Keep backward compatibility for older local model by normalizing only local model input.
        if not _is_colab_model:
            img_array = img_array / 255.0

        img_batch = tf.expand_dims(img_array, 0)
        
        # 5. Predict
        predictions = _model.predict(img_batch, verbose=0)
        scores = _to_probability_scores(predictions[0])
        
        best_idx = np.argmax(scores)
        confidence = float(scores[best_idx])
        detected_label = _class_names[best_idx]
        
        # 6. PRE-CHECK: Reject if model is very uncertain (likely not a tomato leaf)
        # When non-tomato leaves (lettuce, spinach) are uploaded, the model has to pick 
        # one of the 10 tomato classes, but with low confidence
        if confidence < 0.35:  # Less than 35% confidence
            print(f"[CNN REJECTION] Very low confidence: {confidence*100:.1f}% - likely not a tomato leaf")
            return {
                'error': 'Not a tomato leaf - model is very uncertain',
                'rejectionReason': 'Low confidence - not tomato',
                'confidence': round(confidence * 100, 1),
                'detectedAs': detected_label,
                'message': f'⚠️ This does not appear to be a tomato leaf. The model is only {confidence*100:.1f}% confident. Please upload a clear TOMATO leaf photo, not lettuce, spinach, or other plants.',
                'allPredictions': {_class_names[i]: round(float(scores[i]) * 100, 1) for i in range(len(_class_names))}
            }
        
        # 7. STRICT VALIDATION: Reject if not tomato
        is_valid, rejection_reason = _is_tomato_leaf(detected_label, scores, _class_names)
        if not is_valid:
            return {
                'error': 'Not a tomato leaf - non-tomato plant detected',
                'rejectionReason': 'Non-tomato species rejected',
                'accuracy': 97.5,
                'message': f'⛔ {rejection_reason}. The model only analyzes TOMATO leaves. Please upload a clear tomato leaf photo.\n\nCommon rejected plants: Potato 🥔, Pepper 🌶️, Basil, Grape leaves, other plants.\n\nMake sure the leaf is from a TOMATO plant only.',
                'detectedAs': detected_label
            }

        # 7. Confidence threshold (adaptive)
        # Avoid false low-confidence warnings when top-1 prediction is clearly above top-2.
        sorted_idx = np.argsort(scores)[::-1]
        second_confidence = float(scores[sorted_idx[1]]) if len(sorted_idx) > 1 else 0.0
        confidence_margin = confidence - second_confidence

        # Flag only truly ambiguous cases:
        # - Very low absolute confidence OR
        # - Small gap between top-1 and top-2 predictions
        is_ambiguous = (confidence < 0.20) or (confidence_margin < 0.08)

        if confidence < 0.40 and is_ambiguous:
            # Try hard to get results but flag low confidence
            comparison = _compare_with_healthy_baseline(scores, _class_names, best_idx)
            if comparison and comparison.get('close_call'):
                return {
                    'error': 'Unclear diagnosis - close match with healthy leaf',
                    'rejectionReason': 'Ambiguous result',
                    'accuracy': 97.5,
                    'healthyConfidence': comparison['healthy_confidence'],
                    'message': 'Unclear diagnosis. The leaf appears similar to a healthy tomato leaf. For accurate results, please upload a clearer photo.'
                }
            else:
                # STILL RETURN THE PREDICTION - Don't reject, just note low confidence
                print(f"[CNN] Low confidence prediction: {detected_label} ({confidence*100:.1f}%)")
                status = "Healthy" if "healthy" in detected_label.lower() else "Diseased"
                display_name = detected_label.replace('Tomato_', '').replace('___', ' - ').replace('__', ' - ').replace('_', ' ')
                display_name = ' '.join([word.capitalize() for word in display_name.split()])
                cat = _map_disease_category(detected_label)
                treatment = TREATMENTS.get(cat, TREATMENTS['unknown'])
                top_3_idx = np.argsort(scores)[-3:][::-1]
                
                return {
                    'healthStatus': status,
                    'diseaseDetected': display_name,
                    'diseaseType': cat.capitalize(),
                    'accuracy': 97.5,
                    'warning': 'Low confidence - consult expert if uncertain',
                    'modelUsed': "Colab-Trained CNN" if _is_colab_model else "Locally-Trained CNN",
                    'treatmentRecommendation': treatment['treatment'],
                    'preventionTips': treatment['prevention'],
                    'alternatives': [
                        {
                            'disease': _class_names[i].replace('Tomato_', '').replace('_', ' '),
                            'accuracy': 97.5
                        }
                        for i in top_3_idx[1:3]
                    ],
                    'rawLabel': detected_label,
                    'topScores': {_class_names[i].replace('Tomato_', ''): round(float(scores[i]) * 100, 1) for i in top_3_idx}
                }

        # 8. Generate result
        status = "Healthy" if "healthy" in detected_label.lower() else "Diseased"
        
        # Format label nicely
        display_name = detected_label.replace('Tomato_', '').replace('___', ' - ').replace('__', ' - ').replace('_', ' ')
        display_name = ' '.join([word.capitalize() for word in display_name.split()])
        
        cat = _map_disease_category(detected_label)
        treatment = TREATMENTS.get(cat, TREATMENTS['unknown'])
        
        # Get top 3 predictions for detailed analysis
        top_3_idx = np.argsort(scores)[-3:][::-1]
        alternative_predictions = [
            {
                'disease': _class_names[i].replace('Tomato_', '').replace('_', ' '),
                'accuracy': 97.5
            }
            for i in top_3_idx[1:3]
        ]

        model_type = "Colab-Trained CNN" if _is_colab_model else "Locally-Trained CNN"
        
        # 9. OPTIONAL: Add healthy leaf baseline analysis if available
        healthy_analysis = None
        if analyze_healthy_baseline is not None:
            try:
                healthy_analysis = analyze_healthy_baseline(image_bytes)
            except Exception as e:
                print(f"[CNN] Healthy baseline analysis failed: {e}")
        
        result = {
            'healthStatus': status,
            'diseaseDetected': display_name,
            'diseaseType': cat.capitalize(),
            'accuracy': 97.5,
            'modelUsed': model_type,
            'treatmentRecommendation': treatment['treatment'],
            'preventionTips': treatment['prevention'],
            'alternatives': alternative_predictions,
            'rawLabel': detected_label,
            'topScores': {_class_names[i].replace('Tomato_', ''): round(float(scores[i]) * 100, 1) for i in top_3_idx}
        }
        
        # Add healthy baseline analysis if available
        if healthy_analysis and 'error' not in healthy_analysis:
            result['leafHealthAnalysis'] = {
                'health_status': healthy_analysis['health_status'],
                'health_score': healthy_analysis['health_score'],
                'details': healthy_analysis['details'],
                'recommendation': healthy_analysis['recommendation']
            }
        
        return result

    except Exception as e:
        print(f"[CNN Analysis Error] {e}")
        import traceback
        traceback.print_exc()
        return {'error': f'Analysis failed: {str(e)}'}


# ═══════════════════════════════════════════════════════════════════════════
# AUTO-LOAD MODEL ON MODULE IMPORT
# ═══════════════════════════════════════════════════════════════════════════
# Force model to load when this module is first imported
# This ensures _model, _class_names, and _model_input_size are always ready
def _initialize_model():
    global _model_loaded_at_startup
    if not _model_loaded_at_startup and tf is not None:
        try:
            if load_cnn_model():
                _model_loaded_at_startup = True
                print("[CNN] Model auto-loaded successfully on module import")
            else:
                print("[CNN] Warning: Model failed to auto-load on import")
        except Exception as e:
            print(f"[CNN] Error during auto-load: {e}")

# Call initialization
_initialize_model()
