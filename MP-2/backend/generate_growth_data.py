import pandas as pd
import numpy as np
import os

def generate_growth_data(num_samples=1000):
    """
    Generates synthetic plant growth data.
    """
    np.random.seed(42)
    
    plant_types = ['Tomato', 'Basil', 'Rose', 'Lettuce']
    data = []

    for _ in range(num_samples):
        plant = np.random.choice(plant_types)
        
        # Baselines (cm per day approx)
        if plant == 'Tomato':
            growth_factor = 1.5
            max_height = 200
        elif plant == 'Basil':
            growth_factor = 0.8
            max_height = 60
        elif plant == 'Rose':
            growth_factor = 1.0
            max_height = 150
        else: # Lettuce
            growth_factor = 0.5
            max_height = 30
            
        # Random age between 10 and 100 days
        age = np.random.randint(10, 100)
        
        # Logistic growth simulation: Height = Max / (1 + e^(-k*(t-t0)))
        # Simplified linear model for now with noise
        base_height = min(max_height, age * growth_factor)
        
        # Add random noise/variability (sunlight, water, genetics)
        noise = np.random.normal(0, base_height * 0.1) # 10% variability
        height = max(5, base_height + noise) # Minimum 5cm
        
        data.append({
            'PlantType': plant,
            'AgeDays': age,
            'HeightCm': round(height, 2),
            'GrowthRateFactor': growth_factor # Hidden feature for training logic usage
        })

    df = pd.DataFrame(data)
    
    output_path = os.path.join('dataset', 'growth_data.csv')
    df.to_csv(output_path, index=False)
    print(f"Generated {num_samples} records and saved to {output_path}")

if __name__ == "__main__":
    generate_growth_data()
