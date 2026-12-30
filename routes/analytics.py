from flask import Blueprint, render_template
from database.models import Screening
from routes.auth import login_required
from routes.dashboard import _build_volume_and_severity

analytics_bp = Blueprint('analytics', __name__)


@analytics_bp.route('/')
@login_required
def analytics_view():
    all_screenings = Screening.query.order_by(Screening.created_at.desc()).all()
    total = len(all_screenings)
    pending = sum(1 for s in all_screenings if s.review_status == 'PENDING')

    # Confidence histogram buckets: <60, 60-69, 70-79, 80-89, 90-95, 96-100
    conf_bins = [0] * 6
    agree_total = [0] * 5
    agree_match = [0] * 5
    reviewed_count = 0
    matched_count = 0
    avg_conf = 0.0
    avg_quality = 0.0

    for s in all_screenings:
        pct = s.confidence * 100
        avg_conf += pct
        avg_quality += s.quality_overall
        if pct < 60:
            conf_bins[0] += 1
        elif pct < 70:
            conf_bins[1] += 1
        elif pct < 80:
            conf_bins[2] += 1
        elif pct < 90:
            conf_bins[3] += 1
        elif pct < 96:
            conf_bins[4] += 1
        else:
            conf_bins[5] += 1

        if s.verified_grade is not None:
            reviewed_count += 1
            g = max(0, min(4, s.predicted_grade))
            agree_total[g] += 1
            if s.verified_grade == s.predicted_grade:
                agree_match[g] += 1
                matched_count += 1

    base = _build_volume_and_severity(all_screenings)
    chart_data = {
        'volume': base['volume'],
        'severity': base['severity'],
        'confidence': conf_bins,
        'agreement': [round(agree_match[i] / agree_total[i] * 100) if agree_total[i] else 0 for i in range(5)]
    }
    stats = {
        'total': total,
        'avg_conf': f'{(avg_conf / total):.1f}%' if total else '—',
        'avg_quality': f'{(avg_quality / total):.0f}/100' if total else '—',
        'agreement': f'{(matched_count / reviewed_count * 100):.1f}%' if reviewed_count else '—',
        'reviewed': reviewed_count
    }
    return render_template('analytics.html', stats=stats, chart_data=chart_data, pending_reviews_count=pending)
