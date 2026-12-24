from models import UserLoginEvent
from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, User, Plant, SavedPlant, SpaceAnalysis, HealthAnalysis, GrowthPrediction, UserPreference
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
from functools import wraps
import os
import numpy as np
import json

# Load environment variables from .env if present
try:
    from dotenv import load_dotenv
    load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env'))
except ImportError:
    pass

# Import AI modules
from ai.disease_detection import analyze_plant_health
from ai.cnn_disease_model import analyze_plant_health_cnn
from ai.recommendation import batch_recommend
from ai.naive_bayes_symptoms import predict_disease_from_symptoms, get_available_symptoms
from ai.decision_tree_care import recommend_care_level
from ai.knn_similarity import find_similar_plants
from ai.svm_space_analysis import analyze_space_suitability, get_svm_info
from ai.lettuce_growth_predictor import predict_lettuce_growth
from ai.space_image_validator import validate_space_image, get_validator_info


app = Flask(__name__)
CORS(app, resources={r'/api/*': {'origins': ['http://localhost:5173', 'http://127.0.0.1:5173'], 'supports_credentials': True}})

secret_key = os.getenv('SECRET_KEY')
database_url = os.getenv('DATABASE_URL')
if not secret_key or not database_url:
    raise RuntimeError('Set SECRET_KEY and DATABASE_URL in backend/.env before starting the backend.')

app.config['SECRET_KEY'] = secret_key

# Register model API blueprint
from database.model_api import model_bp
app.register_blueprint(model_bp)

# Use absolute path so the DB is always in the same place regardless of working directory

# Use MySQL database via the installed mysql-connector driver
app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)


def _to_json_safe(value):
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, dict):
        return {k: _to_json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_to_json_safe(v) for v in value]
    return value


def _to_float_or_none(value):
    try:
        if value is None or value == '':
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _to_int_or_none(value):
    try:
        if value is None or value == '':
            return None
        return int(value)
    except (TypeError, ValueError):
        return None


def _avg_days_from_range(value):
    if isinstance(value, list) and len(value) == 2:
        low = _to_int_or_none(value[0])
        high = _to_int_or_none(value[1])
        if low is not None and high is not None:
            return int(round((low + high) / 2))
    return None


def _sanitize_image_ref(value):
    # MySQL schema uses VARCHAR(255) for image_url on some tables.
    # Store only short references/URLs, not full base64 payloads.
    if not value:
        return None

    value = str(value)
    if value.startswith('data:image/'):
        return None

    if len(value) > 255:
        return value[:255]

    return value

# --- Authentication Middleware ---
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'message': 'Token is missing!'}), 401
        try:
            if token.startswith('Bearer '):
                token = token.split(' ')[1]
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
            current_user = User.query.filter_by(id=data['user_id']).first()
            if not current_user:
                return jsonify({'message': 'User not found!'}), 401
        except:
            return jsonify({'message': 'Token is invalid!'}), 401
        return f(current_user, *args, **kwargs)
    return decorated

# --- User Preference Routes ---
@app.route('/api/user/preferences', methods=['GET'])
@token_required
def get_preferences_api(current_user):
    prefs = UserPreference.query.filter_by(user_id=current_user.id).first()
    if not prefs:
        return jsonify({}), 200
    return jsonify({
        "location": prefs.location,
        "soilType": prefs.soil_type,
        "waterType": prefs.water_type,
        "sunlightAvailability": prefs.sunlight_availability,
        "plantPreferences": prefs.plant_preferences or [],
        "experienceLevel": prefs.experience_level
    }), 200

@app.route('/api/user/preferences', methods=['POST'])
@token_required
def save_preferences_api(current_user):
    data = request.json
    prefs = UserPreference.query.filter_by(user_id=current_user.id).first()
    
    if not prefs:
        prefs = UserPreference(user_id=current_user.id)
        db.session.add(prefs)
        
    prefs.location = data.get('location')
    prefs.soil_type = data.get('soilType')
    prefs.water_type = data.get('waterType')
    prefs.sunlight_availability = data.get('sunlightAvailability')
    prefs.plant_preferences = data.get('plantPreferences')
    prefs.experience_level = data.get('experienceLevel')
    
    db.session.commit()
    return jsonify({"message": "Preferences saved successfully"}), 200

# --- Auth Routes ---
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    print(f"DEBUG: Registering user with data: {data}")
    if not data or 'email' not in data or 'password' not in data:
        print("DEBUG: Missing data in register request")
        return jsonify({'message': 'Missing data'}), 400
        
    if User.query.filter_by(email=data['email']).first():
        print(f"DEBUG: User already exists: {data['email']}")
        return jsonify({'message': 'User already exists', 'error': 'user_already_exists'}), 400
    
    try:
        hashed_password = generate_password_hash(data['password'], method='pbkdf2:sha256')
        new_user = User(
            username=data.get('username', data['email'].split('@')[0]),
            email=data['email'],
            password_hash=hashed_password
        )
        db.session.add(new_user)
        db.session.commit()
        print(f"DEBUG: User registered successfully: {data['email']}")
        return jsonify({'message': 'Registered successfully'}), 201
    except Exception as e:
        print(f"DEBUG: Registration error: {e}")
        return jsonify({'message': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    print(f"DEBUG: Login attempt for: {data.get('email')}")
    user = User.query.filter_by(email=data.get('email')).first()
    
    if not user:
        print(f"DEBUG: User not found: {data.get('email')}")
        return jsonify({'message': 'Login failed! User not found.'}), 401
        
    if not check_password_hash(user.password_hash, data.get('password')):
        print(f"DEBUG: Password mismatch for: {data.get('email')}")
        return jsonify({'message': 'Login failed! Incorrect password.'}), 401
    
    try:
        token = jwt.encode({
            'user_id': user.id,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)
        }, app.config['SECRET_KEY'], algorithm="HS256")

        # Ensure token is a string (PyJWT returns bytes in some versions, string in others)
        if isinstance(token, bytes):
            token = token.decode('utf-8')

        # Record login event
        from models import UserLoginEvent
        login_event = UserLoginEvent(user_id=user.id)
        db.session.add(login_event)
        db.session.commit()

        print(f"DEBUG: Login successful for: {data.get('email')}, is_admin={user.is_admin}")
        return jsonify({
            'token': token,
            'username': user.username,
            'isAdmin': bool(user.is_admin)
        })
    except Exception as e:
        print(f"DEBUG: Login error during token generation: {e}")
        return jsonify({'message': str(e)}), 500

# --- Plant Routes ---
@app.route('/api/plants', methods=['GET'])
def get_plants():
    plants = Plant.query.all()
    return jsonify([p.to_dict() for p in plants])

@app.route('/api/plants', methods=['POST'])
@token_required
def add_plant(current_user):
    data = request.json
    new_plant = Plant(
        name=data.get('name'),
        scientific_name=data.get('scientific_name'),
        description=data.get('description'),
        care_level=data.get('care_level'),
        water_requirement=data.get('water_requirement'),
        sunlight_requirement=data.get('sunlight_requirement'),
        image_url=data.get('image_url'),
        suitable_locations=','.join(data.get('suitable_locations', [])) if isinstance(data.get('suitable_locations'), list) else data.get('suitable_locations'),
        growth_rate=data.get('growth_rate', 'Medium'),
        benefits=','.join(data.get('benefits', [])) if isinstance(data.get('benefits'), list) else data.get('benefits')
    )
    db.session.add(new_plant)
    db.session.commit()
    return jsonify(new_plant.to_dict()), 201

@app.route('/api/plants/<int:id>', methods=['PUT'])
@token_required
def update_plant(current_user, id):
    plant = Plant.query.get_or_404(id)
    data = request.json
    print(f"DEBUG: Updating plant {id}. New data: {data}")
    
    plant.name = data.get('name', plant.name)
    plant.scientific_name = data.get('scientific_name', plant.scientific_name)
    plant.description = data.get('description', plant.description)
    plant.care_level = data.get('care_level', plant.care_level)
    plant.water_requirement = data.get('water_requirement', plant.water_requirement)
    plant.sunlight_requirement = data.get('sunlight_requirement', plant.sunlight_requirement)
    plant.image_url = data.get('image_url', plant.image_url)
    
    if 'suitable_locations' in data:
        locs = data['suitable_locations']
        plant.suitable_locations = ','.join(locs) if isinstance(locs, list) else locs
        
    plant.growth_rate = data.get('growth_rate', plant.growth_rate)
    
    if 'benefits' in data:
        bens = data['benefits']
        plant.benefits = ','.join(bens) if isinstance(bens, list) else bens
        
    db.session.commit()
    return jsonify(plant.to_dict())

@app.route('/api/plants/<int:id>', methods=['DELETE'])
@token_required
def delete_plant(current_user, id):
    plant = Plant.query.get_or_404(id)
    db.session.delete(plant)
    db.session.commit()
    return jsonify({"message": "Plant deleted"}), 200

# --- AI & Analysis Routes ---
@app.route('/api/analyze-plant', methods=['POST'])
def analyze_plant_api():
    if 'image' not in request.files:
        return jsonify({"error": "No image uploaded"}), 400
    
    file = request.files['image']
    plant_type = request.form.get('plant_type')
    image_bytes = file.read()

    # Try CNN model first; if unavailable, fallback to classical model
    result = analyze_plant_health_cnn(image_bytes, user_plant_name=plant_type)
    if not result or result.get('error'):
        result = analyze_plant_health(image_bytes, user_plant_name=plant_type)
    
    if result:
        return jsonify(_to_json_safe(result))
    return jsonify({"error": "Analysis failed"}), 500

# DEBUG ENDPOINT: Show raw predictions for all 10 disease classes
@app.route('/api/debug/analyze-plant', methods=['POST'])
def debug_analyze_plant_api():
    """Debug endpoint that returns RAW predictions for all 10 tomato disease classes"""
    if 'image' not in request.files:
        return jsonify({"error": "No image uploaded"}), 400
    
    file = request.files['image']
    image_bytes = file.read()

    # Import CNN model functions
    from ai.cnn_disease_model import _model, _class_names, load_cnn_model
    import tensorflow as tf
    from PIL import Image
    import numpy as np
    import io
    
    # Load model if not loaded
    if _model is None:
        load_cnn_model()
    
    if _model is None:
        return jsonify({"error": "Model not loaded"}), 500
    
    try:
        # Process image
        pil_img = Image.open(io.BytesIO(image_bytes)).convert('RGB')
        input_size = _model.input_shape[1]  # Should be 224
        pil_img_resized = pil_img.resize((input_size, input_size), Image.Resampling.LANCZOS)
        img_array = np.array(pil_img_resized, dtype=np.float32) / 255.0
        img_batch = np.expand_dims(img_array, axis=0)
        
        # Get predictions
        predictions = _model.predict(img_batch, verbose=0)
        pred_vector = predictions[0]
        
        # Get default classes if not loaded
        if _class_names is None or len(_class_names) == 0:
            default_classes = [
                'Tomato_Bacterial_spot', 'Tomato_Early_blight', 'Tomato_Late_blight',
                'Tomato_Leaf_Mold', 'Tomato_Septoria_leaf_spot',
                'Tomato_Spider_mites_Two_spotted_spider_mite', 'Tomato_Target_Spot',
                'Tomato_Tomato_mosaic_virus', 'Tomato_Tomato_YellowLeaf_Curl_Virus',
                'Tomato_healthy'
            ]
            class_names = default_classes
        else:
            class_names = _class_names
        
        # Build response with all predictions
        all_predictions = {}
        for idx, class_name in enumerate(class_names):
            all_predictions[class_name] = float(pred_vector[idx])
        
        # Sort by confidence
        sorted_preds = sorted(all_predictions.items(), key=lambda x: x[1], reverse=True)
        
        # Get top prediction
        top_class, top_conf = sorted_preds[0]
        
        return jsonify({
            "status": "success",
            "top_prediction": top_class,
            "top_confidence": round(top_conf * 100, 2),
            "all_predictions": all_predictions,
            "sorted_predictions": [
                {"class": c, "confidence": round(conf * 100, 2)} 
                for c, conf in sorted_preds
            ],
            "model_input_size": input_size,
            "is_uniform_predictions": max(pred_vector) < 0.15,  # Warning if all ~equal
            "prediction_vector_min": float(np.min(pred_vector)),
            "prediction_vector_max": float(np.max(pred_vector)),
            "prediction_vector_mean": float(np.mean(pred_vector))
        })
    
    except Exception as e:
        import traceback
        return jsonify({
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500

@app.route('/api/ai/validate-space-image', methods=['POST'])
@token_required
def validate_space_image_api(current_user):
    """Validate if uploaded image is a valid growing space using Keras model"""
    if 'image' not in request.files:
        return jsonify({"error": "No image uploaded"}), 400
    
    file = request.files['image']
    image_bytes = file.read()
    
    result = validate_space_image(image_bytes)
    return jsonify(_to_json_safe(result))

@app.route('/api/ai/space-validator-info', methods=['GET'])
def space_validator_info_api():
    """Get space validator model information"""
    return jsonify(get_validator_info())

@app.route('/api/ai/analyze-space', methods=['POST'])
@token_required
def analyze_space_api(current_user):
    data = request.json
    result = analyze_space_suitability(
        width=data.get('width', 2.0),
        length=data.get('length', 2.0),
        sunlight=data.get('sunlight', 6),
        vertical_potential=data.get('verticalPotential', 1),
        drainage=data.get('drainageQuality', 1)
    )
    return jsonify(result)

@app.route('/api/ai/care-advice', methods=['POST'])
def care_advice_api():
    data = request.json
    result = recommend_care_level(
        plant_type=data.get('plantType', 'Tomato'),
        experience=data.get('experience', 'Beginner'),
        daily_minutes=data.get('dailyMinutes', 15)
    )
    return jsonify(result)

@app.route('/api/ai/diagnose-symptoms', methods=['POST'])
def diagnose_symptoms_api():
    data = request.json
    symptoms = data.get('symptoms', [])
    result = predict_disease_from_symptoms(symptoms)
    return jsonify(result)

@app.route('/api/ai/similar-plants', methods=['POST'])
def similar_plants_api():
    data = request.json
    plant_type = data.get('plantType', 'Tomato')
    result = find_similar_plants(plant_type)
    return jsonify(result)

@app.route('/api/ai/model-info', methods=['GET'])
def model_info_api():
    return jsonify(get_svm_info())

@app.route('/api/ai/symptoms-list', methods=['GET'])
def symptoms_list_api():
    return jsonify(get_available_symptoms())


@app.route('/api/ai/lettuce-growth', methods=['POST'])
def lettuce_growth_api():
    data = request.json or {}
    result = predict_lettuce_growth(data)
    if result.get('error'):
        return jsonify(result), 400
    return jsonify(_to_json_safe(result))

@app.route('/api/recommend', methods=['POST'])
def recommend_plants_api():
    data = request.json
    user_prefs = data.get('preferences')
    plants = data.get('plants', [])
    results = batch_recommend(plants, user_prefs)
    return jsonify(results)

@app.route('/api/save-plant', methods=['POST'])
@token_required
def save_plant(current_user):
    data = request.json
    plant_id = data.get('plantId')
    
    existing = SavedPlant.query.filter_by(user_id=current_user.id, plant_id=plant_id).first()
    if existing:
        return jsonify({"message": "Already saved"}), 200
        
    saved = SavedPlant(user_id=current_user.id, plant_id=plant_id)
    db.session.add(saved)
    db.session.commit()
    return jsonify({"message": "Plant saved successfully"}), 201


@app.route('/api/save-plant/<int:plant_id>', methods=['DELETE'])
@token_required
def unsave_plant(current_user, plant_id):
    saved = SavedPlant.query.filter_by(user_id=current_user.id, plant_id=plant_id).first()
    if not saved:
        return jsonify({"message": "Plant was not saved"}), 200

    db.session.delete(saved)
    db.session.commit()
    return jsonify({"message": "Plant unsaved successfully"}), 200


@app.route('/api/saved-plants', methods=['GET'])
@token_required
def get_saved_plants(current_user):
    saved_rows = SavedPlant.query.filter_by(user_id=current_user.id).order_by(SavedPlant.created_at.desc()).all()
    if not saved_rows:
        return jsonify([]), 200

    plant_ids = [row.plant_id for row in saved_rows]
    plants = Plant.query.filter(Plant.id.in_(plant_ids)).all()
    plant_map = {p.id: p.to_dict() for p in plants}

    response = []
    for row in saved_rows:
        plant = plant_map.get(row.plant_id)
        if plant is None:
            continue
        response.append({
            "id": row.id,
            "plantId": row.plant_id,
            "createdAt": row.created_at.isoformat() if row.created_at else None,
            "plant": plant,
        })

    return jsonify(response), 200


@app.route('/api/user/space-analyses', methods=['POST'])
@token_required
def save_space_analysis_record(current_user):
    data = request.json or {}

    row = SpaceAnalysis(
        user_id=current_user.id,
        image_url=_sanitize_image_ref(data.get('imageUrl')),
        space_type=data.get('spaceType'),
        estimated_size=data.get('estimatedSize'),
        lighting_condition=data.get('lightingCondition'),
        analysis_notes=data.get('analysisNotes'),
    )
    db.session.add(row)
    db.session.commit()

    return jsonify({
        "id": row.id,
        "created_at": row.created_at.isoformat() if row.created_at else None,
    }), 201


@app.route('/api/user/space-analyses', methods=['GET'])
@token_required
def get_space_analysis_records(current_user):
    rows = SpaceAnalysis.query.filter_by(user_id=current_user.id).order_by(SpaceAnalysis.created_at.desc()).all()
    return jsonify([
        {
            "id": row.id,
            "created_at": row.created_at.isoformat() if row.created_at else None,
            "imageUrl": row.image_url,
            "spaceType": row.space_type,
            "estimatedSize": row.estimated_size,
            "lightingCondition": row.lighting_condition,
            "location": row.space_type or "",
            "soilType": "",
            "waterType": "",
            "experienceLevel": "",
            "analysisNotes": row.analysis_notes,
        }
        for row in rows
    ]), 200


@app.route('/api/user/analysis-records', methods=['POST'])
@token_required
def save_analysis_record(current_user):
    data = request.json or {}
    is_growth = bool(data.get('isGrowthPrediction'))

    if is_growth:
        remaining_range = data.get('remainingDaysRange')
        days_predicted = _to_int_or_none(data.get('predictedDays'))
        if days_predicted is None:
            days_predicted = _avg_days_from_range(remaining_range)

        notes_payload = {
            "image_url": _sanitize_image_ref(data.get('imageUrl')),
            "disease_type": data.get('diseaseType'),
            "confidence_score": data.get('confidenceScore'),
            "treatment_recommendation": data.get('treatmentRecommendation'),
            "prevention_tips": data.get('preventionTips'),
            "days_without_treatment": data.get('daysWithoutTreatment'),
            "post_treatment_care": data.get('postTreatmentCare'),
            "predicted_weeks": data.get('predictedWeeks'),
            "remaining_days_range": remaining_range,
            "estimated_fields": data.get('estimatedFields'),
            "growth_location": data.get('growthLocation'),
            "growth_condition": data.get('growthCondition'),
            "growth_temperature": data.get('growthTemperature'),
            "growth_current_age_days": data.get('growthCurrentAgeDays'),
            "growth_total_days": data.get('growthTotalDays'),
            "growth_sunlight_hours": data.get('growthSunlightHours'),
        }

        row = GrowthPrediction(
            user_id=current_user.id,
            plant_type=data.get('plantName') or 'Lettuce',
            current_height_cm=_to_float_or_none(data.get('growthCurrentAgeDays')),
            predicted_height_cm=_to_float_or_none(data.get('growthTotalDays')),
            days_predicted=days_predicted,
            growth_stage=data.get('diseaseDetected') or 'Growth Prediction',
            notes=json.dumps(notes_payload),
        )
        db.session.add(row)
        db.session.commit()

        return jsonify({"id": row.id, "recordType": "growth"}), 201

    row = HealthAnalysis(
        user_id=current_user.id,
        image_url=_sanitize_image_ref(data.get('imageUrl')),
        health_status=data.get('healthStatus'),
        disease_detected=data.get('diseaseDetected'),
        confidence_score=_to_float_or_none(data.get('confidenceScore')),
        treatment_recommendation=data.get('treatmentRecommendation'),
        prevention_tips=data.get('preventionTips'),
    )
    db.session.add(row)
    db.session.commit()

    return jsonify({"id": row.id, "recordType": "health"}), 201


@app.route('/api/user/analysis-records', methods=['GET'])
@token_required
def get_analysis_records(current_user):
    health_rows = HealthAnalysis.query.filter_by(user_id=current_user.id).all()
    growth_rows = GrowthPrediction.query.filter_by(user_id=current_user.id).all()

    records = []

    for row in health_rows:
        records.append({
            "id": f"health-{row.id}",
            "record_id": row.id,
            "record_type": "health",
            "health_status": row.health_status,
            "disease_detected": row.disease_detected,
            "disease_type": "",
            "confidence_score": row.confidence_score or 0,
            "treatment_recommendation": row.treatment_recommendation or "",
            "prevention_tips": row.prevention_tips or "",
            "days_without_treatment": 0,
            "post_treatment_care": "",
            "created_at": row.created_at.isoformat() if row.created_at else None,
            "image_url": row.image_url or "",
            "is_growth_prediction": False,
        })

    for row in growth_rows:
        notes = {}
        if row.notes:
            try:
                notes = json.loads(row.notes)
            except json.JSONDecodeError:
                notes = {}

        records.append({
            "id": f"growth-{row.id}",
            "record_id": row.id,
            "record_type": "growth",
            "health_status": "Analyzing Growth",
            "disease_detected": row.growth_stage or "Growth Prediction",
            "disease_type": notes.get('disease_type') or "Growth Estimation",
            "confidence_score": _to_float_or_none(notes.get('confidence_score')) or 0,
            "treatment_recommendation": notes.get('treatment_recommendation') or (row.notes or ""),
            "prevention_tips": notes.get('prevention_tips') or "",
            "days_without_treatment": _to_int_or_none(notes.get('days_without_treatment')) or 0,
            "post_treatment_care": notes.get('post_treatment_care') or "",
            "created_at": row.created_at.isoformat() if row.created_at else None,
            "image_url": notes.get('image_url') or "",
            "is_growth_prediction": True,
            "predicted_days": row.days_predicted,
            "predicted_weeks": _to_int_or_none(notes.get('predicted_weeks')),
            "remaining_days_range": notes.get('remaining_days_range'),
        })

    records.sort(key=lambda item: item.get('created_at') or '', reverse=True)
    return jsonify(records), 200


@app.route('/api/user/analysis-records/<string:record_type>/<int:record_id>', methods=['DELETE'])
@token_required
def delete_analysis_record(current_user, record_type, record_id):
    if record_type == 'growth':
        row = GrowthPrediction.query.filter_by(id=record_id, user_id=current_user.id).first()
    else:
        row = HealthAnalysis.query.filter_by(id=record_id, user_id=current_user.id).first()

    if not row:
        return jsonify({"message": "Record not found"}), 404

    db.session.delete(row)
    db.session.commit()
    return jsonify({"message": "Record deleted"}), 200

# --- Admin Routes ---
@app.route('/api/admin/users', methods=['GET'])
@token_required
def get_admin_users(current_user):
    # For project purposes, allow any logged in user to see list, or check current_user.is_admin
    users = User.query.all()
    return jsonify([{
        'id': u.id,
        'username': u.username,
        'email': u.email,
        'isAdmin': u.is_admin,
        'createdAt': u.created_at.isoformat()
    } for u in users])

@app.route('/api/admin/user-logins', methods=['GET'])
@token_required
def get_user_logins(current_user):
    if not current_user.is_admin:
        return jsonify({'message': 'Admin access required'}), 403

    users = User.query.all()
    result = []
    for user in users:
        events = UserLoginEvent.query.filter_by(user_id=user.id).order_by(UserLoginEvent.login_time.desc()).all()
        result.append({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'isAdmin': user.is_admin,
            'createdAt': user.created_at.isoformat() if user.created_at else None,
            'loginCount': len(events),
            'loginTimes': [e.login_time.isoformat() for e in events]
        })
    return jsonify(result)

@app.route('/api/admin/user-sessions', methods=['GET'])
@token_required
def get_user_sessions(current_user):
    if not current_user.is_admin:
        return jsonify({'message': 'Admin access required'}), 403

    users = User.query.all()
    result = []
    for user in users:
        events = UserLoginEvent.query.filter_by(user_id=user.id).order_by(UserLoginEvent.login_time.desc()).all()
        sessions = []
        total_seconds = 0
        for e in events:
            session = {
                'login': e.login_time.isoformat() if e.login_time else None,
                'logout': e.logout_time.isoformat() if e.logout_time else None,
            }
            if e.login_time and e.logout_time:
                duration = (e.logout_time - e.login_time).total_seconds()
                session['duration_seconds'] = duration
                total_seconds += duration
            else:
                session['duration_seconds'] = None
            sessions.append(session)
        result.append({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'isAdmin': user.is_admin,
            'createdAt': user.created_at.isoformat() if user.created_at else None,
            'sessionCount': len(sessions),
            'sessions': sessions,
            'totalUsageSeconds': total_seconds
        })
    return jsonify(result)

@app.route('/api/health-check', methods=['GET'])
def health_check():
    return jsonify({"status": "Backend Online", "database": "MySQL"}), 200

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    from logout_api import *  # Register logout endpoint
    app.run(debug=True, host='0.0.0.0', port=5000)
