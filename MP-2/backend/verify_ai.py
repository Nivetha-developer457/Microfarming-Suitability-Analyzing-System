import requests
import json

BASE_URL = "http://localhost:5001/api"

def test_ai_routes():
    print("Testing AI Space Analysis...")
    try:
        # We need a token for space analysis
        # I'll use the one from previous tests if possible, or just skip the auth part for now 
        # since I added @token_required to analyze-space
        
        # For simplicity in this script, I'll test the non-auth routes first
        
        print("\nTesting Symptoms List...")
        resp = requests.get(f"{BASE_URL}/ai/symptoms-list")
        print(f"Status: {resp.status_code}")
        print(f"Data: {resp.json()[:5]}...")

        print("\nTesting Model Info...")
        resp = requests.get(f"{BASE_URL}/ai/model-info")
        print(f"Status: {resp.status_code}")
        print(f"Data: {resp.json()}")

        print("\nTesting Care Advice...")
        resp = requests.post(f"{BASE_URL}/ai/care-advice", json={
            "plantType": "Tomato",
            "experience": "Beginner",
            "dailyMinutes": 15
        })
        print(f"Status: {resp.status_code}")
        print(f"Data: {resp.json()}")

        print("\nTesting Diagnose Symptoms...")
        resp = requests.post(f"{BASE_URL}/ai/diagnose-symptoms", json={
            "symptoms": ["yellow_leaves", "spots"]
        })
        print(f"Status: {resp.status_code}")
        print(f"Data: {resp.json()}")

        print("\nTesting Similar Plants...")
        resp = requests.post(f"{BASE_URL}/ai/similar-plants", json={
            "plantType": "Tomato"
        })
        print(f"Status: {resp.status_code}")
        print(f"Data: {resp.json()[:3]}...")

    except Exception as e:
        print(f"Error testing routes: {e}")

if __name__ == "__main__":
    test_ai_routes()
