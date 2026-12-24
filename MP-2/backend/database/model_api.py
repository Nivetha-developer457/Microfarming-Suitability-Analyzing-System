# DELETE endpoint for Space Analysis Record

from flask import request, jsonify, Blueprint
from flask_login import current_user

# Define Blueprint
model_bp = Blueprint('model_bp', __name__)

# DELETE endpoint for Space Analysis Record
@model_bp.route('/api/space-analysis-records/<int:record_id>', methods=['DELETE'])
def delete_space_analysis_record(record_id):
    record = SpaceAnalysisRecord.query.get(record_id)
    if record and record.user_id == current_user.id:
        db.session.delete(record)
        db.session.commit()
        return jsonify({"message": "Record deleted."}), 200
    return jsonify({"error": "Record not found or unauthorized."}), 404

# DELETE endpoint for Plant Health Record
@model_bp.route('/api/plant-health-records/<int:record_id>', methods=['DELETE'])
def delete_plant_health_record(record_id):
    record = PlantHealthRecord.query.get(record_id)
    if record and record.user_id == current_user.id:
        db.session.delete(record)
        db.session.commit()
        return jsonify({"message": "Record deleted."}), 200
    return jsonify({"error": "Record not found or unauthorized."}), 404

# DELETE endpoint for Growth Prediction Record
@model_bp.route('/api/growth-prediction-records/<int:record_id>', methods=['DELETE'])
def delete_growth_prediction_record(record_id):
    record = GrowthPredictionRecord.query.get(record_id)
    if record and record.user_id == current_user.id:
        db.session.delete(record)
        db.session.commit()
        return jsonify({"message": "Record deleted."}), 200
    return jsonify({"error": "Record not found or unauthorized."}), 404
import os
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from .models import db, MLModel
from datetime import datetime

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'model_files')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

model_bp = Blueprint('model_bp', __name__)

@model_bp.route('/api/models/upload', methods=['POST'])
def upload_model():
    if 'model_file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['model_file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    filename = secure_filename(file.filename)
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(file_path)

    # Get metadata from form
    model_name = request.form.get('model_name')
    model_type = request.form.get('model_type')
    version = request.form.get('version', '1.0')
    description = request.form.get('description', '')

    # Save metadata to DB
    ml_model = MLModel(
        model_name=model_name,
        model_type=model_type,
        version=version,
        description=description,
        file_path=file_path,
        created_at=datetime.utcnow()
    )
    db.session.add(ml_model)
    db.session.commit()
    return jsonify({'message': 'Model uploaded', 'model_id': ml_model.id}), 201

@model_bp.route('/api/models', methods=['GET'])
def list_models():
    models = MLModel.query.all()
    return jsonify([
        {
            'id': m.id,
            'model_name': m.model_name,
            'model_type': m.model_type,
            'version': m.version,
            'description': m.description,
            'file_path': m.file_path,
            'created_at': m.created_at.isoformat()
        } for m in models
    ])

@model_bp.route('/api/models/<int:model_id>', methods=['GET'])
def get_model_metadata(model_id):
    m = MLModel.query.get_or_404(model_id)
    return jsonify({
        'id': m.id,
        'model_name': m.model_name,
        'model_type': m.model_type,
        'version': m.version,
        'description': m.description,
        'file_path': m.file_path,
        'created_at': m.created_at.isoformat()
    })
