
import sqlite3
import os

db_path = 'instance/micro_farming.db'
if not os.path.exists(db_path):
    db_path = 'micro_farming.db'

print(f"Checking DB: {db_path}")
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    cursor.execute("SELECT id, username, email, password_hash FROM user;")
    users = cursor.fetchall()
    print(f"All Users ({len(users)}):")
    for u in users:
        print(f"ID: {u[0]}, Name: {u[1]}, Email: {u[2]}, PassHash: {u[3][:20]}...")
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()
