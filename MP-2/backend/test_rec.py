from ai.recommendation import batch_recommend

mock_plants = [
    {"id": 1, "name": "Tomato", "suitable_locations": ["Balcony"], "water_requirement": "Medium", "sunlight_requirement": "Full Sun", "soil_type": ["Loamy"], "care_level": "Easy"},
    {"id": 2, "name": "Cactus", "suitable_locations": ["Indoor"], "water_requirement": "Low", "sunlight_requirement": "Full Sun", "soil_type": ["Sandy"], "care_level": "Easy"},
]

mock_prefs = {
    "location": "Balcony",
    "waterType": "Tap",
    "sunlightAvailability": "Morning",
    "soilType": "Loamy",
    "experienceLevel": "Beginner"
}

results = batch_recommend(mock_plants, mock_prefs)
for r in results:
    print(f"Plant: {r['plant_name']} | Score: {r['score']}")
