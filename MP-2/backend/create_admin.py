import os

from app import app, db
from models import User
from werkzeug.security import generate_password_hash

ADMIN_EMAIL = os.getenv('ADMIN_EMAIL')
ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD')
ADMIN_USERNAME = os.getenv('ADMIN_USERNAME')

if not all((ADMIN_EMAIL, ADMIN_PASSWORD, ADMIN_USERNAME)):
    raise SystemExit('Set ADMIN_EMAIL, ADMIN_PASSWORD, and ADMIN_USERNAME in backend/.env before running.')

with app.app_context():
    db.create_all()
    existing = User.query.filter_by(email=ADMIN_EMAIL).first()
    if existing:
        existing.is_admin = True
        existing.password_hash = generate_password_hash(ADMIN_PASSWORD, method='pbkdf2:sha256')
        db.session.commit()
        print(f"Updated existing user '{ADMIN_EMAIL}' as admin.")
    else:
        admin = User(
            username=ADMIN_USERNAME,
            email=ADMIN_EMAIL,
            password_hash=generate_password_hash(ADMIN_PASSWORD, method='pbkdf2:sha256'),
            is_admin=True
        )
        db.session.add(admin)
        db.session.commit()
        print('Admin user created successfully.')

    print('Admin account setup complete.')
