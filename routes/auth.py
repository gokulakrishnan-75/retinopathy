from functools import wraps
from flask import Blueprint, request, jsonify, render_template, redirect, session
from flask_jwt_extended import create_access_token
from database.models import db, User

auth_bp = Blueprint('auth', __name__)


def login_required(fn):
    """Open-access mode: allow direct access to all pages without login."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)
    return wrapper


def admin_required(fn):
    """Open-access mode: allow direct clinical review actions without login."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)
    return wrapper


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return redirect('/dashboard/')

    is_json = request.is_json
    data = request.get_json(silent=True) if is_json else request.form
    username = (data.get('username') or data.get('email') or '').strip().lower()
    password = data.get('password') or ''

    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password):
        token = create_access_token(identity=str(user.id), additional_claims={'role': user.role})
        session['user'] = user.to_dict()
        if is_json:
            return jsonify({'access_token': token, 'user': user.to_dict()})
    elif is_json:
        return jsonify({'error': 'Invalid username or password'}), 401
    return redirect('/dashboard/')


@auth_bp.route('/logout', methods=['GET', 'POST'])
def logout():
    session.pop('user', None)
    return redirect('/dashboard/')
