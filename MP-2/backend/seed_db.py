
from app import app, db, Plant
from sqlalchemy import text
import sys
import pandas as pd
import os

def seed_database():
    print("Seed script started...")
    with app.app_context():
        print("Checking connection to DB...")
        try:
            # Simple check
            db.session.execute(text('SELECT 1'))
            print("Connection successful!")
        except Exception as e:
            print(f"Connection failed: {e}")
            print("Please check your internet connection (IPv4/IPv6) or firewall.")
            sys.exit(1)

        print("Clearing existing plants...")
        try:
            db.session.query(Plant).delete()
            db.session.commit()
        except Exception as e:
            print(f"Error clearing table (might be empty already or table missing): {e}")
            db.session.rollback()
            # If table is missing, try creating it
            try:
                print("Attempting to create tables...")
                db.create_all()
                print("Tables created.")
            except Exception as e2:
                print(f"Could not create tables: {e2}")

        print("Inserting new plant data from dataset file...")
        dataset_dir = os.path.join(os.path.dirname(__file__), 'dataset')
        full_csv_path = os.path.join(dataset_dir, 'plant_recommendation_full.csv')
        csv_path = os.path.join(dataset_dir, 'plant_recommendation_template.csv')
        excel_path = os.path.join(dataset_dir, 'plant_dataset.xlsx')
        try:
            if os.path.exists(full_csv_path):
                print(f"Using full CSV dataset: {full_csv_path}")
                df = pd.read_csv(full_csv_path)
            elif os.path.exists(csv_path):
                print(f"Using CSV dataset: {csv_path}")
                df = pd.read_csv(csv_path)
            elif os.path.exists(excel_path):
                print(f"Using Excel dataset: {excel_path}")
                df = pd.read_excel(excel_path)
            else:
                raise FileNotFoundError("No dataset found. Expected plant_recommendation_template.csv or plant_dataset.xlsx")

            print(df.head())
            print(f"Total rows read: {len(df)}")
            plants = []
            for _, row in df.iterrows():
                suitable_locations = row.get('suitable_locations', '')
                benefits = row.get('benefits', '')

                if isinstance(suitable_locations, list):
                    suitable_locations = ','.join([str(v).strip() for v in suitable_locations if str(v).strip()])
                if isinstance(benefits, list):
                    benefits = ','.join([str(v).strip() for v in benefits if str(v).strip()])

                plant = Plant(
                    name=row.get('name', ''),
                    scientific_name=row.get('scientific_name', ''),
                    description=row.get('description', ''),
                    care_level=row.get('care_level', ''),
                    water_requirement=row.get('water_requirement', ''),
                    sunlight_requirement=row.get('sunlight_requirement', ''),
                    growth_rate=row.get('growth_rate', ''),
                    suitable_locations='' if pd.isna(suitable_locations) else str(suitable_locations),
                    image_url='' if pd.isna(row.get('image_url', '')) else str(row.get('image_url', '')),
                    benefits='' if pd.isna(benefits) else str(benefits)
                )
                plants.append(plant)
            db.session.add_all(plants)
            db.session.commit()
            print(f"Successfully added {len(plants)} plants to the database from Excel!")
        except Exception as e:
            print(f"Error inserting plants from Excel: {e}")
            db.session.rollback()

if __name__ == '__main__':
    seed_database()
