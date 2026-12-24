from sqlalchemy import create_engine, text
from urllib.parse import quote_plus

# Connection Details
# Region: ap-south-1 (Mumbai) - Identified via IP of db.kyxsvqiojpvtmvctatxx.supabase.co
# Pooler Host: aws-0-ap-south-1.pooler.supabase.com
# User: postgres.kyxsvqiojpvtmvctatxx
# Password: agalnivi04@!.

password = "agalnivi04@!."
encoded_password = quote_plus(password)
db_url = f"postgresql://postgres.kyxsvqiojpvtmvctatxx:{encoded_password}@aws-1-ap-south-1.pooler.supabase.com:6543/postgres"

print(f"Connecting to: {db_url.replace(encoded_password, '******')}")

try:
    engine = create_engine(db_url)
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version();"))
        print("Connection Successful!")
        print(f"DB Version: {result.fetchone()[0]}")
        
        # Check Table Names
        print("Checking tables:")
        tables_res = connection.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';"))
        for row in tables_res:
            print(f" - {row[0]}")
            
        # Check plant table
        count_plant = connection.execute(text("SELECT count(*) FROM plant;")).fetchone()[0]
        print(f"Table 'plant' count: {count_plant}")

        # Check plants table
        count_plants = connection.execute(text("SELECT count(*) FROM plants;")).fetchone()[0]
        print(f"Table 'plants' count: {count_plants}")

        # Check Policies
        print("\nChecking policies:")
        policies_res = connection.execute(text("SELECT tablename, policyname FROM pg_policies;"))
        for row in policies_res:
             print(f" - {row[0]}: {row[1]}")
             
        # Add policies for user_preferences if missing and RLS enabled
        if connection.execute(text("SELECT relrowsecurity FROM pg_class WHERE relname = 'user_preferences';")).fetchone()[0]:
             print("\nAdding policies for user_preferences (if missing)...")
             try:
                 connection.execute(text("CREATE POLICY \"Users can manage own preferences\" ON user_preferences FOR ALL USING (auth.uid() = user_id);"))
                 connection.commit()
                 print("Policy created on user_preferences.")
             except Exception as e:
                 print(f"Policy creation skipped: {e}")

        # Add policies for space_analyses
        if connection.execute(text("SELECT relrowsecurity FROM pg_class WHERE relname = 'space_analyses';")).fetchone()[0]:
             print("Adding policies for space_analyses (if missing)...")
             try:
                 connection.execute(text("CREATE POLICY \"Users can manage own space_analyses\" ON space_analyses FOR ALL USING (auth.uid() = user_id);"))
                 connection.commit()
                 print("Policy created on space_analyses.")
             except Exception as e:
                 print(f"Policy creation skipped: {e}")

        # Add policies for recommendations
        if connection.execute(text("SELECT relrowsecurity FROM pg_class WHERE relname = 'recommendations';")).fetchone()[0]:
             print("Adding policies for recommendations (if missing)...")
             try:
                 connection.execute(text("CREATE POLICY \"Users can manage own recommendations\" ON recommendations FOR ALL USING (auth.uid() = user_id);"))
                 connection.commit()
                 print("Policy created on recommendations.")
             except Exception as e:
                 print(f"Policy creation skipped: {e}")




except Exception as e:
    print("\nConnection Failed!")
    print(f"Error: {e}")
    if "Tenant or user not found" in str(e):
        print("\nDIAGNOSIS: The Region/Host is correct (ap-south-1), but the Supavisor pooler could not find your project.")
        print("POSSIBLE CAUSES:")
        print("1. The project 'kyxsvqiojpvtmvctatxx' is PAUSED in the Supabase Dashboard. (Most Likely)")
        print("2. The project is effectively in a different region despite the IP resolution (Unlikely).")
        print("3. Code/Auth replication lag.")
