from flask import Blueprint, render_template, send_file
from database.models import Screening
from routes.auth import login_required
from services.report_service import build_screening_pdf

reports_bp = Blueprint('reports', __name__)


@reports_bp.route('/')
@login_required
def reports_index():
    records = [s.to_template_dict() for s in Screening.query.order_by(Screening.created_at.desc()).all()]
    pending = sum(1 for r in records if r['status'] == 'PENDING')
    return render_template('history.html', screenings=records, pending_reviews_count=pending)


@reports_bp.route('/<case_code>/pdf')
@login_required
def download_pdf(case_code):
    scr = Screening.query.filter_by(case_code=case_code).first()
    if not scr:
        return render_template('error.html', message=f'Report for {case_code} not found.', code=404), 404
    pdf_buffer = build_screening_pdf(scr.to_template_dict())
    return send_file(
        pdf_buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f'RetinaAI_Report_{case_code}.pdf'
    )
