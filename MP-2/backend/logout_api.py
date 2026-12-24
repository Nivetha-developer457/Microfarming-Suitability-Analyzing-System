from flask import request, jsonify
from models import db, UserLoginEvent
from app import app
from datetime import datetime
from app import token_required

@app.route('/api/logout', methods=['POST'])
@token_required
def logout(current_user):
    # Find the latest login event without a logout_time
    event = UserLoginEvent.query.filter_by(user_id=current_user.id, logout_time=None).order_by(UserLoginEvent.login_time.desc()).first()
    if event:
        event.logout_time = datetime.utcnow()
        db.session.commit()
        return jsonify({'message': 'Logout recorded.'})
    else:
        return jsonify({'message': 'No active session found.'}), 404
