import requests
import json

BASE_URL = "http://localhost:5001"

def test_update_plant_image():
    # 1. Login to get token
    login_data = {"email": "admin@test.com", "password": "admin123"}
    print(f"Logging in with {login_data['email']}...")
    login_res = requests.post(f"{BASE_URL}/api/login", json=login_data)
    
    if login_res.status_code != 200:
        print(f"Login failed: {login_res.text}")
        return
        
    token = login_res.json().get('token')
    print(f"Received token: {token[:20]}...")
    headers = {"Authorization": f"Bearer {token}"}
    
    # 2. Get first plant ID
    plants_res = requests.get(f"{BASE_URL}/api/plants")
    plants = plants_res.json()
    if not plants:
        print("No plants found to update.")
        return
        
    plant = plants[0]
    plant_id = plant['id']
    old_image = plant['image_url']
    new_image = "https://images.unsplash.com/photo-1523348837708-15d4a09cfac2?auto=format&fit=crop&w=800&q=80"
    
    print(f"Updating plant '{plant['name']}' (ID: {plant_id})")
    print(f"Old Image: {old_image}")
    
    # 3. Update image
    update_data = {"image_url": new_image}
    update_res = requests.put(f"{BASE_URL}/api/plants/{plant_id}", json=update_data, headers=headers)
    
    if update_res.status_code == 200:
        print("Update successful!")
        # 4. Verify
        verify_res = requests.get(f"{BASE_URL}/api/plants")
        updated_plant = next(p for p in verify_res.json() if p['id'] == plant_id)
        print(f"New Image: {updated_plant['image_url']}")
        if updated_plant['image_url'] == new_image:
            print("Verification PASSED")
        else:
            print("Verification FAILED")
    else:
        print(f"Update failed with status {update_res.status_code}: {update_res.text}")

if __name__ == "__main__":
    test_update_plant_image()
