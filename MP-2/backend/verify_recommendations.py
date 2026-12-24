import requests
import json

BASE_URL = "http://localhost:5001"

def test_recommendations(preferences):
    # We need a token, but for scoring logic we can test the function directly in a script 
    # OR use an existing user. Let's try to find a user first.
    
    print(f"\nTesting recommendations with preferences: {preferences.get('plantPreferences')}")
    
    # Since the backend route /api/recommend expects a token, 
    # I'll simulate the logic by calling calculate_weighted_score directly if possible,
    # or just use the API if I had a token.
    # Given I can run python, I'll just import the function.
    
    import sys
    sys.path.append('.')
    from app import app, db, Plant
    from ai.recommendation import batch_recommend
    
    with app.app_context():
        plants = [p.to_dict() for p in Plant.query.all()]
        print(f"Total plants in DB: {len(plants)}")
        
        results = batch_recommend(plants, preferences)
        
        print("\nTop 5 Recommendations:")
        for i, res in enumerate(results[:5]):
            print(f"{i+1}. {res['plant_name']} - Score: {res['score']}%")
            # Check benefits
            p = Plant.query.get(res['plant_id'])
            print(f"   Benefits: {p.benefits}")

if __name__ == "__main__":
    # Test 1: Flowering
    test_recommendations({
        'plantPreferences': ['Flowering'],
        'location': 'Balcony',
        'soilType': 'Potting Mix',
        'waterType': 'Tap',
        'sunlightAvailability': 'Full Day',
        'experienceLevel': 'Beginner'
    })
    
    # Test 2: Medicinal
    test_recommendations({
        'plantPreferences': ['Medicinal'],
        'location': 'Indoor',
        'soilType': 'Sandy',
        'waterType': 'Filtered',
        'sunlightAvailability': 'Morning',
        'experienceLevel': 'Intermediate'
    })
