from app import app, db, Plant
import json

# Example user preferences (customize as needed)
user_preferences = {
    "location": "balcony",
    "spaceType": "balcony",
    "verticalPotential": 0,
    "svmSpaceCategory": -1,
    "waterType": "tap",
    "sunlightAvailability": "full day",
    "soilType": "",
    "weatherTemperature": 25,
    "experienceLevel": "beginner",
    "plantPreferences": ["Edible", "Aromatic", "Air Purifying"]
}

from ai.recommendation import batch_recommend

with app.app_context():
    plants = Plant.query.all()
    plant_dicts = [p.to_dict() for p in plants]
    results = batch_recommend(plant_dicts, user_preferences)
    for r in results:
        print(f"{r['plant_name']} - Score: {r['score']} - Recommended: {r['is_recommended']}")
