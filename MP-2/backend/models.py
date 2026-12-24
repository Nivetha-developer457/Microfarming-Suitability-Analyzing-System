
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class UserLoginEvent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    login_time = db.Column(db.DateTime, default=datetime.utcnow)
    logout_time = db.Column(db.DateTime, nullable=True)



class UserPreference(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    location = db.Column(db.String(100))
    soil_type = db.Column(db.String(50))
    water_type = db.Column(db.String(50))
    sunlight_availability = db.Column(db.String(50))
    plant_preferences = db.Column(db.JSON) # List of strings
    experience_level = db.Column(db.String(50))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Plant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    scientific_name = db.Column(db.String(100))
    description = db.Column(db.Text)
    care_level = db.Column(db.String(50))
    water_requirement = db.Column(db.String(50))
    sunlight_requirement = db.Column(db.String(50))
    image_url = db.Column(db.Text)
    suitable_locations = db.Column(db.String(255)) # Comma separated
    growth_rate = db.Column(db.String(50))
    benefits = db.Column(db.Text) # Comma separated or JSON string

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "scientific_name": self.scientific_name,
            "description": self.description,
            "care_level": self.care_level,
            "water_requirement": self.water_requirement,
            "sunlight_requirement": self.sunlight_requirement,
            "image_url": self.image_url,
            "suitable_locations": self.suitable_locations.split(',') if self.suitable_locations else [],
            "growth_rate": self.growth_rate,
            "benefits": self.benefits.split(',') if self.benefits else []
        }

class SavedPlant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    plant_id = db.Column(db.Integer, db.ForeignKey('plant.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class SpaceAnalysis(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    image_url = db.Column(db.String(255))
    space_type = db.Column(db.String(50))
    estimated_size = db.Column(db.String(50))
    lighting_condition = db.Column(db.String(50))
    analysis_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class HealthAnalysis(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    image_url = db.Column(db.String(255))
    health_status = db.Column(db.String(50))
    disease_detected = db.Column(db.String(100))
    confidence_score = db.Column(db.Float)
    treatment_recommendation = db.Column(db.Text)
    prevention_tips = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class GrowthPrediction(db.Model):
    __tablename__ = 'growth_prediction'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    plant_type = db.Column(db.String(100))
    current_height_cm = db.Column(db.Float)
    predicted_height_cm = db.Column(db.Float)
    days_predicted = db.Column(db.Integer)
    growth_stage = db.Column(db.String(100))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
