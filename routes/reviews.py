from datetime import datetime
from flask import Blueprint, render_template, request, redirect, flash, session
from database.models import db, Screening
from routes.auth import login_required, admin_required

reviews_bp = Blueprint('reviews', __name__)


@reviews_bp.route('/')
@login_required
def reviews_queue():
    all_rows = [s.to_template_dict() for s in Screening.query.order_by(Screening.created_at.desc()).all()]
    grouped = {
        'PENDING': [r for r in all_rows if r['status'] == 'PENDING'],
        'REVIEWED': [r for r in all_rows if r['status'] == 'REVIEWED'],
        'REFERRED': [r for r in all_rows if r['status'] == 'REFERRED'],
        'CLOSED': [r for r in all_rows if r['status'] == 'CLOSED'],
    }
    return render_template('reviews.html', grouped=grouped, screenings=all_rows, pending_reviews_count=len(grouped['PENDING']))


@reviews_bp.route('/<case_code>', methods=['POST'])
@admin_required
def update_review(case_code):
    scr = Screening.query.filter_by(case_code=case_code).first()
    if not scr:
        flash(f'Case {case_code} not found.', 'error')
        return redirect('/reviews/')

    new_status = (request.form.get('status') or scr.review_status).upper()
    if new_status in ('PENDING', 'REVIEWED', 'REFERRED', 'CLOSED'):
        scr.review_status = new_status
    if request.form.get('verified_grade') is not None:
        scr.verified_grade = int(request.form.get('verified_grade'))
    if request.form.get('follow_up'):
        scr.follow_up = request.form.get('follow_up')
    if request.form.get('notes') is not None:
        scr.notes = request.form.get('notes')

    user = session.get('user') or {}
    scr.reviewed_by = user.get('name', 'Administrator')
    scr.reviewed_at = datetime.utcnow()
    db.session.commit()

    flash(f'Updated {case_code} to {scr.review_status}.', 'success')
    return redirect(f'/screening/{case_code}')
