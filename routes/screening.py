import os
import json
import uuid
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, flash, current_app, send_from_directory, session
from config import Config
from database.models import db, Patient, Screening
from routes.auth import login_required
from services.image_quality import assess_image_quality
from services.prediction_service import predict_dr
from services.explainability import generate_gradcam_overlay
from services.model_service import ModelService

screening_bp = Blueprint('screening', __name__)
_model_service = ModelService()
_model_service.load_model()


def _allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS


@screening_bp.route('/media/original/<filename>')
@login_required
def media_original(filename):
    folder = os.path.join(current_app.root_path, Config.ORIGINAL_UPLOAD)
    return send_from_directory(folder, secure_filename(filename))


@screening_bp.route('/media/results/<filename>')
@login_required
def media_result(filename):
    folder = os.path.join(current_app.root_path, Config.RESULT_UPLOAD)
    return send_from_directory(folder, secure_filename(filename))


@screening_bp.route('/history')
@login_required
def history():
    records = [s.to_template_dict() for s in Screening.query.order_by(Screening.created_at.desc()).all()]
    pending = sum(1 for r in records if r['status'] == 'PENDING')
    return render_template('history.html', screenings=records, pending_reviews_count=pending)


@screening_bp.route('/new', methods=['GET', 'POST'])
@login_required
def new_screening():
    pending = Screening.query.filter_by(review_status='PENDING').count()
    patients = Patient.query.order_by(Patient.created_at.desc()).all()
    if request.method == 'GET':
        return render_template('screening_new.html', patients=patients, pending_reviews_count=pending)

    patient_code = (request.form.get('patient_id') or '').strip()
    eye_side = (request.form.get('eye_side') or 'OD').strip().upper()
    patient = Patient.query.filter_by(anonymous_id=patient_code).first()
    if not patient:
        flash('Please register and select a patient before screening.', 'warn')
        return redirect('/patients/new')

    file = request.files.get('fundus_image')
    if not file or file.filename == '':
        flash('Please upload a fundus image (PNG, JPG, or JPEG).', 'error')
        return redirect('/screening/new')

    if not _allowed_file(file.filename):
        flash('Invalid file format. Allowed: PNG, JPG, JPEG.', 'error')
        return redirect('/screening/new')

    ext = file.filename.rsplit('.', 1)[1].lower()
    stored_name = secure_filename(f'{uuid.uuid4().hex[:12]}.{ext}')
    upload_dir = os.path.join(current_app.root_path, Config.ORIGINAL_UPLOAD)
    os.makedirs(upload_dir, exist_ok=True)
    save_path = os.path.join(upload_dir, stored_name)
    file.save(save_path)

    quality = assess_image_quality(save_path)
    pred = predict_dr(save_path, _model_service)

    next_num = Screening.query.count() + 1
    case_code = f'SCR-{next_num:04d}'
    while Screening.query.filter_by(case_code=case_code).first():
        next_num += 1
        case_code = f'SCR-{next_num:04d}'

    heatmap_name = f'gradcam_{case_code}.jpg'
    heatmap_path = os.path.join(current_app.root_path, Config.RESULT_UPLOAD, heatmap_name)
    generate_gradcam_overlay(save_path, heatmap_path, pred['grade'])

    user = session.get('user') or {}
    scr = Screening(
        case_code=case_code,
        patient_id=patient.id,
        eye_side=eye_side,
        image_filename=stored_name,
        heatmap_filename=heatmap_name,
        predicted_grade=pred['grade'],
        predicted_label=pred['label'],
        confidence=pred['confidence'],
        uncertainty=pred['uncertainty'],
        reliability_tier=pred['reliability_tier'],
        probabilities_json=json.dumps(pred['probabilities']),
        quality_overall=quality['overall'],
        quality_sharpness=quality['sharpness'],
        quality_brightness=quality['brightness'],
        quality_contrast=quality['contrast'],
        quality_status=quality['status'],
        review_status='PENDING',
        notes=pred['notes'],
        created_by=user.get('username', 'user')
    )
    db.session.add(scr)
    db.session.commit()
    flash(f'Screening {case_code} saved.', 'success')
    return redirect(f'/screening/{case_code}')


@screening_bp.route('/<case_code>')
@login_required
def screening_result(case_code):
    scr = Screening.query.filter_by(case_code=case_code).first()
    if not scr:
        return render_template('error.html', message=f'Screening case {case_code} not found.', code=404), 404
    pending = Screening.query.filter_by(review_status='PENDING').count()
    return render_template('screening_result.html', screening=scr.to_template_dict(), pending_reviews_count=pending)
