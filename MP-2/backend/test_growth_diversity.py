import os
import sys
import json
from ai.growth_prediction import predict_growth_detailed

def test_growth_diversity():
    plants = ['Tomato', 'Potato', 'Pepper', 'Basil', 'UnknownPlant']
    print(f"{'Plant':<15} | {'Predicted Days':<15} | {'Status':<15}")
    print("-" * 50)
    
    for plant in plants:
        res = predict_growth_detailed(25.0, 60.0, 6.0, plant)
        print(f"{plant:<15} | {res['predicted_days']:<15} | {res['status']:<15}")

if __name__ == "__main__":
    test_growth_diversity()
