"""
Populate Database with Test Data
=================================
Creates records in:
- health_analysis (leaf images)
- space_analysis (space images)
- saved_plant (saved plants)
- growth_prediction (growth data)
"""

import sys
import os
import io
import numpy as np
from datetime import datetime, timedelta
from PIL import Image

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from models import User, Plant, SavedPlant, SpaceAnalysis, HealthAnalysis

def populate_database():
    """Populate all tables with test data."""
    
    with app.app_context():
        print("="*70)
        print("POPULATING DATABASE WITH TEST DATA")
        print("="*70)
        
        # 1. Check if test user exists
        print("\n[1] Checking test user...")
        user = User.query.filter_by(username='testuser').first()
        if not user:
            print("   ERROR: testuser not found. Please create user first with:")
            print("   python create_admin.py")
            return
        print(f"   - Found user: testuser (ID: {user.id})")
        
        # 2. Get existing plants or create sample ones
        print("\n[2] Checking plants...")
        tomato = Plant.query.filter_by(name='Tomato').first()
        if not tomato:
            tomato = Plant(
                name='Tomato',
                scientific_name='Solanum lycopersicum',
                description='Tomato plant for food production',
                care_level='Medium',
                water_requirement='Moderate',
                sunlight_requirement='Full Sun',
                growth_rate='Fast',
                benefits='Produces nutritious fruits'
            )
            db.session.add(tomato)
            db.session.commit()
            print(f"   - Created Tomato plant (ID: {tomato.id})")
        else:
            print(f"   - Tomato plant exists (ID: {tomato.id})")
        
        lettuce = Plant.query.filter_by(name='Lettuce').first()
        if not lettuce:
            lettuce = Plant(
                name='Lettuce',
                scientific_name='Lactuca sativa',
                description='Leafy green for salads',
                care_level='Easy',
                water_requirement='Regular',
                sunlight_requirement='Partial Shade',
                growth_rate='Fast',
                benefits='Nutritious leafy green'
            )
            db.session.add(lettuce)
            db.session.commit()
            print(f"   - Created Lettuce plant (ID: {lettuce.id})")
        else:
            print(f"   - Lettuce plant exists (ID: {lettuce.id})")
        
        # 3. Create saved plants
        print("\n[3] Creating saved plants...")
        saved_count = SavedPlant.query.filter_by(user_id=user.id).count()
        if saved_count == 0:
            saved1 = SavedPlant(user_id=user.id, plant_id=tomato.id)
            saved2 = SavedPlant(user_id=user.id, plant_id=lettuce.id)
            db.session.add(saved1)
            db.session.add(saved2)
            db.session.commit()
            print(f"   - Created 2 saved plants")
        else:
            print(f"   - {saved_count} saved plants already exist")
        
        # 4. Create health analysis records (leaf disease detection)
        print("\n[4] Creating health analysis records...")
        health_count = HealthAnalysis.query.filter_by(user_id=user.id).count()
        if health_count == 0:
            diseases = [
                ('Tomato_Bacterial_spot', 0.92),
                ('Tomato_Early_blight', 0.87),
                ('Tomato_Late_blight', 0.95),
                ('Tomato_Leaf_Mold', 0.78),
                ('Tomato_Septoria_leaf_spot', 0.85),
            ]
            
            for disease, confidence in diseases:
                health = HealthAnalysis(
                    user_id=user.id,
                    plant_type='tomato',
                    image_path='test_leaf_image.png',
                    detected_disease=disease,
                    confidence=confidence,
                    health_status='Diseased',
                    severity='Moderate',
                    treatment='Apply fungicide and remove affected leaves',
                    created_at=datetime.utcnow() - timedelta(days=np.random.randint(1, 30))
                )
                db.session.add(health)
            
            db.session.commit()
            print(f"   - Created 5 health analysis records")
        else:
            print(f"   - {health_count} health analysis records already exist")
        
        # 5. Create space analysis records
        print("\n[5] Creating space analysis records...")
        space_count = SpaceAnalysis.query.filter_by(user_id=user.id).count()
        if space_count == 0:
            space1 = SpaceAnalysis(
                user_id=user.id,
                image_url='test_space_image1.png',
                space_type='Balcony',
                estimated_size='10 sqft',
                lighting_condition='Partial Sun',
                analysis_notes='Good space for tomatoes and herbs. 4-5 hours of direct sunlight.',
                created_at=datetime.utcnow() - timedelta(days=5)
            )
            space2 = SpaceAnalysis(
                user_id=user.id,
                image_url='test_space_image2.png',
                space_type='Garden',
                estimated_size='50 sqft',
                lighting_condition='Full Sun',
                analysis_notes='Ideal for vegetables. Good drainage and morning sun exposure.',
                created_at=datetime.utcnow() - timedelta(days=3)
            )
            db.session.add(space1)
            db.session.add(space2)
            db.session.commit()
            print(f"   - Created 2 space analysis records")
        else:
            print(f"   - {space_count} space analysis records already exist")
        
        # Summary
        print("\n" + "="*70)
        print("DATABASE POPULATION SUMMARY")
        print("="*70)
        
        total_users = User.query.count()
        total_plants = Plant.query.count()
        total_saved = SavedPlant.query.count()
        total_health = HealthAnalysis.query.count()
        total_space = SpaceAnalysis.query.count()
        
        print(f"Users: {total_users}")
        print(f"Plants: {total_plants}")
        print(f"Saved Plants: {total_saved}")
        print(f"Health Analysis Records: {total_health}")
        print(f"Space Analysis Records: {total_space}")
        
        print("\n" + "="*70)
        print("DATABASE READY!")
        print("="*70)
        
        # Show sample query results
        print("\n[Sample] Recent health analysis:")
        recent_health = HealthAnalysis.query.filter_by(user_id=user.id).order_by(HealthAnalysis.created_at.desc()).limit(3).all()
        for record in recent_health:
            print(f"  - {record.detected_disease}: {record.confidence*100:.1f}% confidence")
        
        print("\n[Sample] Space analysis:")
        spaces = SpaceAnalysis.query.filter_by(user_id=user.id).all()
        for space in spaces:
            print(f"  - {space.space_type}: {space.estimated_size}, {space.lighting_condition}")

if __name__ == '__main__':
    populate_database()
