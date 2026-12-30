from datetime import datetime, timedelta
from flask import Blueprint, render_template
from database.models import Screening, Patient
from routes.auth import login_required

dashboard_bp = Blueprint('dashboard', __name__)


def _build_volume_and_severity(all_screenings):
    today = datetime.utcnow().date()
    days = [today - timedelta(days=i) for i in range(6, -1, -1)]
    day_labels = [d.strftime('%a') for d in days]
    total_by_day = [0] * 7
    ref_by_day = [0] * 7
    severity = [0] * 5

    for s in all_screenings:
        severity[max(0, min(4, s.predicted_grade))] += 1
        d = s.created_at.date() if s.created_at else None
        if d in days:
            idx = days.index(d)
            total_by_day[idx] += 1
            if s.predicted_grade >= 2:
                ref_by_day[idx] += 1

    return {
        'volume': {'labels': day_labels, 'total': total_by_day, 'referable': ref_by_day},
        'severity': severity
    }


@dashboard_bp.route('/')
@login_required
def dashboard_view():
    all_screenings = Screening.query.order_by(Screening.created_at.desc()).all()
    total = len(all_screenings)
    pending = sum(1 for s in all_screenings if s.review_status == 'PENDING')
    referable = sum(1 for s in all_screenings if s.predicted_grade >= 2)
    high_conf = sum(1 for s in all_screenings if s.confidence >= 0.90)
    high_conf_pct = f"{(high_conf / total * 100):.0f}%" if total else "—"

    stats = {
        'total_screenings': total,
        'total_patients': Patient.query.count(),
        'pending_reviews': pending,
        'referable_cases': referable,
        'high_conf_pct': high_conf_pct
    }
    chart_data = _build_volume_and_severity(all_screenings)
    recent = [s.to_template_dict() for s in all_screenings[:6]]
    return render_template('dashboard.html', stats=stats, recent_screenings=recent, chart_data=chart_data, pending_reviews_count=pending)
