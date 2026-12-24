from app import app
from models import db, User
from werkzeug.security import generate_password_hash

with app.app_context():
    user = User.query.filter_by(email='test_new@gmail.com').first()
    if user:
        user.password_hash = generate_password_hash('testpassword')
        db.session.commit()
        print("Password reset for test_new@gmail.com")
    else:
        print("User not found")
