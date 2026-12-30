import os
import logging
from flask import Flask, render_template, redirect, url_for, flash, session
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from config import Config
from database.database import init_db
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.patients import patients_bp
from routes.screening import screening_bp
from routes.reviews import reviews_bp
from routes.analytics import analytics_bp
from routes.reports import reports_bp
from services.model_service import ModelService

# Configure logging
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    filename='logs/app.log',
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
CORS(app)
jwt = JWTManager(app)

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
app.register_blueprint(patients_bp, url_prefix='/patients')
app.register_blueprint(screening_bp, url_prefix='/screening')
app.register_blueprint(reviews_bp, url_prefix='/reviews')
app.register_blueprint(analytics_bp, url_prefix='/analytics')
app.register_blueprint(reports_bp, url_prefix='/reports')

# Initialize database
init_db(app)

# Load model on startup
model_service = ModelService()
model_loaded = model_service.load_model()

@app.context_processor
def inject_globals():
    return {
        'app_name': Config.APP_NAME,
        'model_loaded': model_loaded,
        'model_info': model_service.get_model_info(),
        'current_user': session.get('user')
    }

@app.route('/')
def index():
    return redirect(url_for('dashboard.dashboard_view'))

@app.route('/settings')
def settings_view():
    return render_template('settings.html')

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', message="Page not found", code=404), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Server error: {error}")
    return render_template('error.html', message="Internal server error", code=500), 500

if __name__ == '__main__':
    print('', flush=True)
    print('  Retina AI Screening is running!', flush=True)
    print('  Open in browser: http://127.0.0.1:5000', flush=True)
    print('', flush=True)
    app.run(host='0.0.0.0', port=5000, debug=False)