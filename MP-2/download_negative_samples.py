import os
import requests
import random
import time

# Directory where we want the images
TARGET_DIR = os.path.join(os.path.dirname(__file__), 'backend', 'dataset', 'disease_images', 'Invalid_Non_Plant')

# Ensure directory exists
if not os.path.exists(TARGET_DIR):
    os.makedirs(TARGET_DIR)

# List of search terms to get random non-plant images
search_terms = ['person', 'wall', 'car', 'furniture', 'building', 'animal', 'street', 'room', 'sky']

print(f"Downloading random negative samples to {TARGET_DIR}...")

for i in range(20):
    try:
        # Use Picsum or similar placeholder service for random real-world photos
        # Adding a random seed to execution time to ensure variety
        seed = int(time.time() * 1000) + i
        term = random.choice(search_terms)
        
        # Unsplash source URL (redirects to a real image)
        url = f"https://picsum.photos/seed/{seed}/64/64" 
        
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            file_path = os.path.join(TARGET_DIR, f"invalid_{i}.jpg")
            with open(file_path, 'wb') as f:
                f.write(response.content)
            print(f"Downloaded image {i+1}/20")
        else:
            print(f"Failed to download image {i+1}")
            
    except Exception as e:
        print(f"Error downloading image {i+1}: {e}")
        
print("Download complete.")
