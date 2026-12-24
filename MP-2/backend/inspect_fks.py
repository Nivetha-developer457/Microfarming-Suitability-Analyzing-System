from app import app, db
from sqlalchemy import text

with app.app_context():
    # Check foreign keys pointing to 'plant' or 'plants'
    query = text("""
        SELECT
            conname AS constraint_name,
            conrelid::regclass AS table_name,
            confrelid::regclass AS foreign_table_name,
            pg_get_constraintdef(oid) AS constraint_definition
        FROM
            pg_constraint
        WHERE
            contype = 'f' AND confrelid::regclass::text IN ('plant', 'plants');
    """)
    result = db.session.execute(query)
    for row in result:
        print(row)
