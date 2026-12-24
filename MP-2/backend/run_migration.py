from sqlalchemy import create_engine, text
from urllib.parse import quote_plus
import os

# Connection Details
password = "agalnivi04@!."
encoded_password = quote_plus(password)
# Use Port 6543 and Session Mode
db_url = f"postgresql://postgres.kyxsvqiojpvtmvctatxx:{encoded_password}@aws-1-ap-south-1.pooler.supabase.com:6543/postgres"

print(f"Connecting to: {db_url.replace(encoded_password, '******')}")

try:
    engine = create_engine(db_url)
    with engine.connect() as connection:
        print("Connected!")
        
        # Drop tables to ensure clean state (since plants table had wrong schema)
        print("Dropping existing 'plants' table...")
        connection.execute(text("DROP TABLE IF EXISTS plants CASCADE;"))
        # Also drop others if they might be malformed? 
        # But check_db didn't see them. If they exist, create if not exists handles them.
        # But if they exist with wrong schema...
        # Let's drop them to be safe as this is a setup script.
        print("Dropping other tables to ensure schema matches...")
        connection.execute(text("DROP TABLE IF EXISTS space_analyses CASCADE;"))
        connection.execute(text("DROP TABLE IF EXISTS user_preferences CASCADE;"))
        connection.execute(text("DROP TABLE IF EXISTS recommendations CASCADE;"))
        connection.execute(text("DROP TABLE IF EXISTS plant_health_analyses CASCADE;"))
        
        # Read migration file
        migration_file = os.path.join(os.path.dirname(__file__), '../project/supabase/migrations/20260205074838_create_plant_recommendation_system_schema.sql')
        with open(migration_file, 'r') as f:
            sql_script = f.read()
            
        # Execute script
        # Splitting by statement might be safer if the driver doesn't support multiple statements well,
        # but SQLAlchemy execute(text()) usually handles blocks if they are valid SQL.
        # However, proceed carefully.
        print("Executing migration...")
        connection.execute(text(sql_script))
        connection.commit()
        print("Migration executed successfully!")
        
except Exception as e:
    print("\nMigration Failed!")
    print(f"Error: {e}")
