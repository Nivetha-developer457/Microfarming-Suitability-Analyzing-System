import psycopg2
from urllib.parse import quote_plus

password = 'agalnivi04@!.'
encoded_password = quote_plus(password)
project_ref = 'kyxsvqiojpvtmvctatxx'
db_name = 'postgres'

# List of common Supabase pooler regions
regions = [
    'aws-0-ap-south-1',      # Mumbai
    'aws-0-ap-southeast-1',  # Singapore
    'aws-0-us-east-1',       # N. Virginia
    'aws-0-eu-central-1',    # Frankfurt
    'aws-0-eu-west-2',       # London
    'aws-0-us-west-1',       # N. California
]

print("Starting connectivity diagnostics...")
print(f"Project: {project_ref}")

success = False

for region in regions:
    host = f"{region}.pooler.supabase.com"
    user = f"postgres.{project_ref}"
    uri = f"postgresql://{user}:{encoded_password}@{host}:5432/{db_name}"
    
    print(f"\nTesting region: {region} ({host})...")
    try:
        conn = psycopg2.connect(uri, connect_timeout=5)
        conn.close()
        print(f"SUCCESS! Connected to {region}")
        print(f"Update your app.py to use host: {host}")
        success = True
        break
    except psycopg2.OperationalError as e:
        error_msg = str(e).strip()
        print(f"Failed: {error_msg}")
        if "Tenant or user not found" in error_msg:
            print("  -> Project not found in this region.")
        elif "password authentication failed" in error_msg:
            print("  -> Password incorrect (Network OK!).")
            # If password matches, we found the region but auth failed.
            success = True
            print("  -> Update app.py to use this host, check password.")
            break
        elif "timeout" in error_msg.lower():
            print("  -> Time out (Network unreachable).")
    except Exception as e:
        print(f"Error: {e}")

if not success:
    print("\nDiagnostics finished. Could not connect to any region.")
    print("Possibilities:")
    print("1. The project 'kyxsvqiojpvtmvctatxx' is PAUSED in Supabase Dashboard.")
    print("2. The password 'agalnivi04@!.' is incorrect.")
    print("3. Your firewall block port 5432.")
