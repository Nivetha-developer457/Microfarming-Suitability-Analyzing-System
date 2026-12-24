import requests
import json

BASE_URL = "http://localhost:5001/api"

def get_token():
    # Login as test user
    res = requests.post(f"{BASE_URL}/login", json={
        "email": "test_new@gmail.com",
        "password": "testpassword"
    })
    return res.json().get('token')

def test_preferences():
    token = get_token()
    if not token:
        print("Failed to get token")
        return

    headers = {"Authorization": f"Bearer {token}"}
    
    print("\n1. Saving Preferences...")
    prefs = {
        "location": "Chennai",
        "soilType": "Loamy",
        "waterType": "Tap",
        "sunlightAvailability": "Full Day",
        "plantPreferences": ["Edible", "Medicinal"],
        "experienceLevel": "Intermediate"
    }
    res = requests.post(f"{BASE_URL}/user/preferences", json=prefs, headers=headers)
    print(f"Status: {res.status_code}, Response: {res.json()}")

    print("\n2. Fetching Preferences...")
    res = requests.get(f"{BASE_URL}/user/preferences", headers=headers)
    print(f"Status: {res.status_code}, Response: {res.json()}")

if __name__ == "__main__":
    test_preferences()
