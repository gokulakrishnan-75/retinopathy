import io
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from config import Config


def build_screening_pdf(screening_dict):
    """Generate a clean hospital-ready PDF screening report in memory using ReportLab."""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    w, h = A4

    # Header bar
    c.setFillColor(colors.HexColor('#0B1727'))
    c.rect(0, h - 92, w, 92, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont('Helvetica-Bold', 20)
    c.drawString(42, h - 44, Config.APP_NAME)
    c.setFont('Helvetica', 10.5)
    c.setFillColor(colors.HexColor('#5EEAD4'))
    c.drawString(42, h - 64, 'Automated Diabetic Retinopathy Screening Report')

    c.setFillColor(colors.white)
    c.setFont('Helvetica-Bold', 10)
    c.drawRightString(w - 42, h - 40, f"Case: {screening_dict['id']}")
    c.setFont('Helvetica', 9.5)
    c.drawRightString(w - 42, h - 55, f"Patient: {screening_dict['patient_id']}")
    c.drawRightString(w - 42, h - 70, f"Date: {screening_dict['date']}")

    # Summary block
    y = h - 138
    c.setFillColor(colors.HexColor('#0F172A'))
    c.setFont('Helvetica-Bold', 13)
    c.drawString(42, y, 'AI-Assisted Diagnostic Summary')
    y -= 26

    rows = [
        ('Eye Scanned', screening_dict.get('eye', '')),
        ('Predicted DR Grade', f"Grade {screening_dict['grade']} / 4 — {screening_dict['label']}"),
        ('Confidence Score', f"{screening_dict['confidence'] * 100:.1f}%"),
        ('Uncertainty (Entropy)', f"{screening_dict['uncertainty'] * 100:.1f}%"),
        ('Image Quality', f"{screening_dict['quality']['overall']}/100 ({screening_dict['quality']['status']})"),
        ('Review Status', screening_dict['status']),
    ]
    c.setFont('Helvetica', 10.5)
    for key, val in rows:
        c.setFillColor(colors.HexColor('#475569'))
        c.drawString(48, y, key)
        c.setFillColor(colors.HexColor('#0F172A'))
        c.setFont('Helvetica-Bold', 10.5)
        c.drawString(210, y, str(val))
        c.setFont('Helvetica', 10.5)
        c.setStrokeColor(colors.HexColor('#E2E8F0'))
        c.line(42, y - 7, w - 42, y - 7)
        y -= 24

    # Class Probabilities
    y -= 16
    c.setFont('Helvetica-Bold', 13)
    c.setFillColor(colors.HexColor('#0F172A'))
    c.drawString(42, y, '5-Class Probability Distribution')
    y -= 22
    probs = screening_dict.get('probs', [0.2] * 5)
    for idx, name in enumerate(Config.CLASS_NAMES):
        pct = probs[idx] * 100.0
        c.setFont('Helvetica', 10)
        c.setFillColor(colors.HexColor('#334155'))
        c.drawString(48, y, name)
        c.setFillColor(colors.HexColor('#E2E8F0'))
        c.rect(175, y - 2, 260, 10, fill=1, stroke=0)
        c.setFillColor(colors.HexColor('#0D9488') if idx == screening_dict['grade'] else colors.HexColor('#94A3B8'))
        c.rect(175, y - 2, max(2, 260 * probs[idx]), 10, fill=1, stroke=0)
        c.setFillColor(colors.HexColor('#0F172A'))
        c.drawRightString(w - 48, y, f'{pct:.1f}%')
        y -= 20

    # Notes
    y -= 18
    c.setFont('Helvetica-Bold', 13)
    c.drawString(42, y, 'Clinical Findings & Notes')
    y -= 20
    c.setFont('Helvetica', 10)
    c.setFillColor(colors.HexColor('#334155'))
    note = screening_dict.get('notes') or 'No clinical notes recorded.'
    c.drawString(48, y, note[:105])
    if len(note) > 105:
        c.drawString(48, y - 15, note[105:210])

    # Footer disclaimer
    c.setStrokeColor(colors.HexColor('#CBD5E1'))
    c.line(42, 68, w - 42, 68)
    c.setFont('Helvetica-Oblique', 8.5)
    c.setFillColor(colors.HexColor('#64748B'))
    c.drawString(42, 50, Config.DISCLAIMER)

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer
