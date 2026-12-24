from app import app, db
from sqlalchemy import text

def migrate():
    with app.app_context():
        try:
            print("Starting migration: Changing plant_id type in recommendations table...")
            
            # Step 1: Drop the existing plant_id column (which is UUID)
            # and potentially wait for constraints to be cleared
            db.session.execute(text("ALTER TABLE recommendations DROP COLUMN IF EXISTS plant_id CASCADE;"))
            
            # Step 2: Add the plant_id column back as INTEGER
            db.session.execute(text("ALTER TABLE recommendations ADD COLUMN plant_id INTEGER;"))
            
            # Optionally add a foreign key if appropriate, but since 'plant' uses integer ID, 
            # and 'recommendations' expects it, this matches the Flask model.
            
            db.session.commit()
            print("Migration successful: plant_id is now an INTEGER.")
            
        except Exception as e:
            db.session.rollback()
            print(f"Migration failed: {str(e)}")

if __name__ == '__main__':
    migrate()
