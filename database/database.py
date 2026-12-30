import os
from sqlalchemy import inspect
from database.models import db, User


def init_db(app):
    """Initialize SQLite database with clean schema and default login accounts only (no sample clinical data)."""
    base_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    db_dir = os.path.join(base_dir, 'database')
    os.makedirs(db_dir, exist_ok=True)
    os.makedirs(os.path.join(base_dir, 'logs'), exist_ok=True)
    os.makedirs(os.path.join(base_dir, 'uploads', 'original'), exist_ok=True)
    os.makedirs(os.path.join(base_dir, 'uploads', 'results'), exist_ok=True)
    os.makedirs(os.path.join(base_dir, 'models'), exist_ok=True)

    uri = app.config.get('SQLALCHEMY_DATABASE_URI', '')
    if uri == 'sqlite:///database/screening.db':
        db_path = os.path.join(db_dir, 'screening.db').replace('\\', '/')
        app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'

    db.init_app(app)
    with app.app_context():
        inspector = inspect(db.engine)
        if 'users' in inspector.get_table_names():
            cols = {c['name'] for c in inspector.get_columns('users')}
            if 'username' not in cols:
                # Rebuild old schema cleanly (only contained sample seed data)
                db.drop_all()
        db.create_all()
        _ensure_default_users()


def _ensure_default_users():
    """Create default admin and public user accounts if they do not exist."""
    defaults = [
        ('Administrator', 'admin', 'admin', 'ADMIN'),
        ('Public User', 'user', 'user', 'PUBLIC'),
    ]
    changed = False
    for name, username, password, role in defaults:
        if not User.query.filter_by(username=username).first():
            u = User(name=name, username=username, role=role)
            u.set_password(password)
            db.session.add(u)
            changed = True
    if changed:
        db.session.commit()
