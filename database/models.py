from datetime import datetime
import json
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(40), nullable=False, default='PUBLIC')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def initials(self):
        parts = [p for p in (self.name or self.username or 'U').strip().split() if p]
        if len(parts) >= 2:
            return (parts[0][0] + parts[-1][0]).upper()
        return (parts[0][:2] if parts else 'U').upper()

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'username': self.username,
            'role': self.role,
            'initials': self.initials
        }


class Patient(db.Model):
    __tablename__ = 'patients'

    id = db.Column(db.Integer, primary_key=True)
    anonymous_id = db.Column(db.String(40), unique=True, nullable=False, index=True)
    age = db.Column(db.Integer, nullable=False)
    sex = db.Column(db.String(10), nullable=False, default='U')
    diabetes_type = db.Column(db.String(40), nullable=False, default='Type 2')
    diabetes_duration = db.Column(db.Float, nullable=True, default=0.0)
    hba1c = db.Column(db.Float, nullable=True)
    hypertension = db.Column(db.String(30), nullable=True, default='no')
    site = db.Column(db.String(120), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    screenings = db.relationship('Screening', backref='patient', lazy=True, cascade='all, delete-orphan')


class Screening(db.Model):
    __tablename__ = 'screenings'

    id = db.Column(db.Integer, primary_key=True)
    case_code = db.Column(db.String(30), unique=True, nullable=False, index=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    eye_side = db.Column(db.String(10), nullable=False, default='OD')
    image_filename = db.Column(db.String(255), nullable=True)
    heatmap_filename = db.Column(db.String(255), nullable=True)

    predicted_grade = db.Column(db.Integer, nullable=False, default=0)
    predicted_label = db.Column(db.String(60), nullable=False, default='No DR')
    confidence = db.Column(db.Float, nullable=False, default=0.0)
    uncertainty = db.Column(db.Float, nullable=False, default=0.0)
    reliability_tier = db.Column(db.String(30), nullable=False, default='MEDIUM')
    probabilities_json = db.Column(db.Text, nullable=False, default='[0.2,0.2,0.2,0.2,0.2]')

    quality_overall = db.Column(db.Integer, nullable=False, default=0)
    quality_sharpness = db.Column(db.Integer, nullable=False, default=0)
    quality_brightness = db.Column(db.Integer, nullable=False, default=0)
    quality_contrast = db.Column(db.Integer, nullable=False, default=0)
    quality_status = db.Column(db.String(20), nullable=False, default='PASS')

    review_status = db.Column(db.String(20), nullable=False, default='PENDING')
    verified_grade = db.Column(db.Integer, nullable=True)
    follow_up = db.Column(db.String(160), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    reviewed_by = db.Column(db.String(120), nullable=True)
    reviewed_at = db.Column(db.DateTime, nullable=True)
    created_by = db.Column(db.String(80), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def probs(self):
        try:
            vals = json.loads(self.probabilities_json)
            if isinstance(vals, list) and len(vals) == 5:
                return [float(x) for x in vals]
        except Exception:
            pass
        return [0.2, 0.2, 0.2, 0.2, 0.2]

    def to_template_dict(self):
        eye_display = 'OD (Right)' if self.eye_side == 'OD' else 'OS (Left)' if self.eye_side == 'OS' else self.eye_side
        return {
            'id': self.case_code,
            'patient_id': self.patient.anonymous_id if self.patient else 'UNKNOWN',
            'eye': eye_display,
            'eye_short': self.eye_side,
            'date': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else '',
            'time': self.created_at.strftime('%H:%M') if self.created_at else '',
            'grade': self.predicted_grade,
            'label': self.predicted_label,
            'confidence': self.confidence,
            'conf': self.confidence,
            'uncertainty': self.uncertainty,
            'q': self.quality_overall,
            'quality': {
                'overall': self.quality_overall,
                'sharpness': self.quality_sharpness,
                'brightness': self.quality_brightness,
                'contrast': self.quality_contrast,
                'status': self.quality_status
            },
            'status': self.review_status,
            'verified_grade': self.verified_grade if self.verified_grade is not None else self.predicted_grade,
            'follow_up': self.follow_up or '',
            'probs': self.probs,
            'notes': self.notes or '',
            'image_filename': self.image_filename,
            'heatmap_filename': self.heatmap_filename,
            'reviewed_by': self.reviewed_by or ''
        }
