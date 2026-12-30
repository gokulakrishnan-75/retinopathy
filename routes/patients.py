from flask import Blueprint, render_template, request, redirect, flash
from database.models import db, Patient, Screening
from routes.auth import login_required

patients_bp = Blueprint('patients', __name__)


def _patient_row(p):
    scans = sorted(p.screenings, key=lambda s: s.created_at, reverse=True)
    labels = ['No DR', 'Mild DR', 'Moderate DR', 'Severe DR', 'Proliferative DR']
    if scans:
        worst = max(s.predicted_grade for s in scans)
        last_date = scans[0].created_at.strftime('%Y-%m-%d')
        status = scans[0].review_status
        label = labels[worst]
    else:
        worst = None
        last_date = '—'
        status = '—'
        label = 'Not screened'
    return {
        'anon_id': p.anonymous_id,
        'age': p.age,
        'sex': p.sex,
        'dm_type': p.diabetes_type,
        'duration': f'{int(p.diabetes_duration or 0)} yrs',
        'last_date': last_date,
        'grade': worst,
        'label': label,
        'status': status,
        'scans': len(scans)
    }


@patients_bp.route('/')
@login_required
def list_patients():
    patients = [_patient_row(p) for p in Patient.query.order_by(Patient.created_at.desc()).all()]
    pending = Screening.query.filter_by(review_status='PENDING').count()
    return render_template('patients.html', patients=patients, pending_reviews_count=pending)


@patients_bp.route('/new', methods=['GET', 'POST'])
@login_required
def new_patient():
    pending = Screening.query.filter_by(review_status='PENDING').count()
    if request.method == 'GET':
        next_num = Patient.query.count() + 1
        return render_template('patient_new.html', suggested_id=f'PT-{next_num:04d}', pending_reviews_count=pending)

    anon_id = (request.form.get('anonymous_id') or '').strip().upper()
    if not anon_id:
        flash('Anonymous patient ID is required.', 'error')
        return redirect('/patients/new')

    if Patient.query.filter_by(anonymous_id=anon_id).first():
        flash(f'Patient ID {anon_id} already exists.', 'warn')
        return redirect('/patients/new')

    p = Patient(
        anonymous_id=anon_id,
        age=int(request.form.get('age') or 0),
        sex=request.form.get('sex') or 'O',
        diabetes_type=request.form.get('diabetes_type') or 'Type 2',
        diabetes_duration=float(request.form.get('diabetes_duration') or 0),
        hba1c=float(request.form['hba1c']) if request.form.get('hba1c') else None,
        hypertension=request.form.get('hypertension') or 'no',
        site=request.form.get('site') or '',
        notes=request.form.get('notes') or ''
    )
    db.session.add(p)
    db.session.commit()
    flash(f'Patient {anon_id} added.', 'success')

    if request.form.get('action') == 'save_and_screen':
        return redirect(f'/screening/new?patient={anon_id}')
    return redirect('/patients/')


@patients_bp.route('/<anon_id>')
@login_required
def patient_detail(anon_id):
    patient = Patient.query.filter_by(anonymous_id=anon_id).first_or_404()
    latest = Screening.query.filter_by(patient_id=patient.id).order_by(Screening.created_at.desc()).first()
    if latest:
        return redirect(f'/screening/{latest.case_code}')
    flash(f'No screenings recorded yet for {anon_id}.', 'info')
    return redirect(f'/screening/new?patient={anon_id}')
