
import requests

BASE_URL = "http://localhost:5000/api"

def test_login(email, password):
    print(f"Testing login for {email}...")
    try:
        resp = requests.post(f"{BASE_URL}/login", json={"email": email, "password": password})
        print(f"Status: {resp.status_code}")
        print(f"Response: {resp.text}")
    except Exception as e:
        print(f"Error: {e}")

def test_register(email, username, password):
    print(f"Testing register for {email}...")
    try:
        resp = requests.post(f"{BASE_URL}/register", json={"email": email, "username": username, "password": password})
        print(f"Status: {resp.status_code}")
        print(f"Response: {resp.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # Test existing user
    test_login("santhiyap@gmail.com", "123456")
    # Test wrong email from screenshot
    test_login("santhiya@gmail.com", "123456")
    # Test registration
    test_register("test_new@gmail.com", "Tester", "password123")
