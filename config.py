import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-change'
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///database/screening.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload paths
    UPLOAD_FOLDER = 'uploads'
    ORIGINAL_UPLOAD = os.path.join(UPLOAD_FOLDER, 'original')
    RESULT_UPLOAD = os.path.join(UPLOAD_FOLDER, 'results')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB

    # Model
    MODEL_PATH = 'models/model.keras'
    IMAGE_WIDTH = 224
    IMAGE_HEIGHT = 224
    CLASS_NAMES = [
        'No DR',
        'Mild DR',
        'Moderate DR',
        'Severe DR',
        'Proliferative DR'
    ]  # Override if different

    # Reliability thresholds
    HIGH_CONFIDENCE = 0.90
    MEDIUM_CONFIDENCE = 0.70

    # App name
    APP_NAME = "Retina AI Screening"

    # Medical disclaimer
    DISCLAIMER = "AI-assisted screening only. Final clinical decisions must be made by a qualified healthcare professional."
    
    # Add near other config
    MOCK_MODE = True   # Set to False for production with real model