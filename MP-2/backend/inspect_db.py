from app import app, db
from sqlalchemy import inspect

with app.app_context():
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()
    print("Tables in DB:", tables)
    
    for table in tables:
        columns = inspector.get_columns(table)
        print(f"Columns in {table}:", [c['name'] for c in columns])
