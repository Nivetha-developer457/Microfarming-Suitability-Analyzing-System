from app import app, db
from sqlalchemy import inspect
import os

output_file = "schema_report.txt"

with app.app_context():
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()
    
    with open(output_file, "w") as f:
        f.write(f"Tables found: {tables}\n")
        
        for table in tables:
            f.write(f"\n--- Table: {table} ---\n")
            columns = inspector.get_columns(table)
            for column in columns:
                f.write(f"Column: {column['name']} | Type: {column['type']}\n")

print(f"Schema report written to {os.path.abspath(output_file)}")
