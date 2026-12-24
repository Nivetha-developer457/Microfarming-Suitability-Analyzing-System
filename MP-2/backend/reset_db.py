from app import app, db
import os

with app.app_context():
    print("Dropping Plant table if it exists...")
    # More robust drop
    try:
        db.session.execute(db.text('DROP TABLE IF EXISTS plant'))
        db.session.commit()
        print("Plant table dropped.")
    except Exception as e:
        print(f"Error dropping table: {e}")
    
    print("Creating all tables (including new Plant schema)...")
    db.create_all()
    print("Database schema updated.")
