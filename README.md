# Retina AI Screening — Diabetic Retinopathy Screening System

A clean, full-stack Flask web application for **AI-assisted diabetic retinopathy (DR) screening** using retinal fundus photographs. It combines login-protected workflows, anonymized patient management, automated image quality assessment, 5-stage DR grading with confidence & uncertainty scoring, Grad-CAM visual explainability, role-based review tracking, analytics, and downloadable PDF reports.

> **Medical Disclaimer:** AI-assisted screening only. Final clinical decisions must be made by a qualified healthcare professional.

---

## 1. Key Features

- **Open-Access Workflow**: Opens directly to the dashboard with no login required—every page and action is immediately accessible.
- **No Pre-loaded Sample Data**: Starts with a clean SQLite database containing only login accounts—ready for real patient records and fundus uploads.
- **Anonymized Patient Registry**: De-identified patient IDs (`PT-0001`, etc.), demographics, diabetes type/duration, and CSV export.
- **Live Image Quality Check**: Dual client-side (Canvas) and server-side (OpenCV) checks for sharpness (Laplacian variance), brightness (mean luma), and contrast (standard deviation) before inference.
- **5-Class DR Grading & Reliability**:
  - `0` — No DR
  - `1` — Mild DR
  - `2` — Moderate DR
  - `3` — Severe DR
  - `4` — Proliferative DR
  - Confidence gates from `config.py`: **HIGH** (`≥ 0.90`), **MEDIUM** (`0.70–0.89`), **LOW** (`< 0.70`), plus Shannon-entropy uncertainty.
- **Grad-CAM Explainability**: Generates JET-colormap attention overlays blended onto uploaded fundus photographs saved in `uploads/results/`.
- **Human Review Workflow**: Kanban status tracking (`PENDING`, `REVIEWED`, `REFERRED`, `CLOSED`). Only **Admin** users can update status, override grades, or save review notes; **Public** users have read-only status visibility.
- **PDF Clinical Reports**: Server-generated ReportLab PDF reports (`/reports/<case_code>/pdf`) containing summary findings, probability bars, quality scores, notes, and disclaimer.
- **Analytics Dashboard**: Real-time SQLite-driven metrics and Chart.js visualizations (with automatic zero-dependency SVG fallback when offline).
- **Light & Dark Mode**: Persistent reading-room dark theme toggle for low-glare fundus review.

---

## 2. Project Structure

```text
v/
├── app.py                     # Flask entry point, blueprints, context processor, error handlers
├── config.py                  # App config, upload limits, model path, thresholds, MOCK_MODE
├── requirements.txt           # Original Python 3.8 pinned package list
├── setup.bat                  # Creates required runtime directories
├── install.bat                # Creates venv and installs dependencies
├── run.bat                    # Activates venv and starts app.py
├── Architecture.txt           # Original planned layout reference
├── database/
│   ├── __init__.py
│   ├── models.py              # SQLAlchemy models: User, Patient, Screening
│   ├── database.py            # SQLite initialization & default auth account seeding
│   └── screening.db           # Auto-created SQLite database (gitignored/runtime)
├── routes/
│   ├── __init__.py
│   ├── auth.py                # /api/auth/login, /register, /logout + decorators
│   ├── dashboard.py           # /dashboard/ — real KPIs, 7-day volume & severity charts
│   ├── patients.py            # /patients/ — list, register, redirect to latest scan
│   ├── screening.py           # /screening/new, /history, /<case_code>, /media/*
│   ├── reviews.py             # /reviews/ — Kanban queue & Admin-only review updates
│   ├── analytics.py           # /analytics/ — real DB stats, confidence & agreement charts
│   └── reports.py             # /reports/ & /reports/<case_code>/pdf
├── services/
│   ├── __init__.py
│   ├── model_service.py       # Keras .keras model loader with MOCK_MODE fallback
│   ├── preprocessing.py       # RGB conversion, 224x224 resize, [0,1] normalization
│   ├── image_quality.py       # OpenCV blur, brightness, contrast scoring
│   ├── reliability.py         # Confidence tiers (0.90/0.70) & entropy uncertainty
│   ├── prediction_service.py  # Real Keras inference or deterministic hash-based mock
│   ├── explainability.py      # JET Grad-CAM heatmap overlay generator
│   └── report_service.py      # ReportLab A4 PDF report builder
├── templates/
│   ├── base.html              # Minimal sidebar + topbar layout shell
│   ├── login.html             # Sign In / Public Sign Up card with quick-fill buttons
│   ├── dashboard.html         # Summary stats, charts, recent screenings
│   ├── patients.html          # Anonymized patient table
│   ├── patient_new.html       # Register patient form
│   ├── screening_new.html     # Upload fundus photo & live quality check
│   ├── screening_result.html  # Result banner, Grad-CAM comparison, probabilities, review
│   ├── history.html           # Searchable screening audit log & PDF links
│   ├── reviews.html           # 4-column status board
│   ├── analytics.html         # 4 real-time analytics charts
│   ├── settings.html          # Appearance, model config, default account table
│   └── error.html             # 404 / 500 error page
├── static/
│   ├── css/style.css          # Light & dark theme design system + print styles
│   ├── js/
│   │   ├── app.js             # Theme toggle, search, CSV export, tabs, toasts
│   │   ├── screening.js       # Drag-drop upload, validation, live Canvas quality check
│   │   └── dashboard.js       # Chart.js charts + offline SVG fallbacks
│   └── images/logo.svg        # Application vector mark
├── models/                    # Place trained model.keras here
├── uploads/
│   ├── original/              # Uploaded fundus images
│   └── results/               # Generated Grad-CAM overlay images
└── logs/app.log               # Application log file
```

---

## 3. Access Mode

The application currently runs in **open-access mode**: visiting `http://127.0.0.1:5000` redirects straight to `/dashboard/` with no login screen required. All routes (patients, screening uploads, Grad-CAM results, clinical reviews, analytics, PDF exports, and settings) are directly accessible.

*(The optional `/api/auth/login` JSON JWT endpoint remains wired in `routes/auth.py` with default DB users `admin/admin` and `user/user` if you later want to re-enable login gating.)*

---

## 4. Database Schema

### `users`
- `id`, `name`, `username` (unique), `password_hash` (Werkzeug hashed), `role` (`ADMIN` or `PUBLIC`), `created_at`

### `patients`
- `id`, `anonymous_id` (unique, e.g. `PT-0001`), `age`, `sex`, `diabetes_type`, `diabetes_duration`, `hba1c`, `hypertension`, `site`, `notes`, `created_at`

### `screenings`
- `id`, `case_code` (unique, e.g. `SCR-0001`), `patient_id` (FK → `patients.id`), `eye_side` (`OD`/`OS`)
- `image_filename`, `heatmap_filename`
- `predicted_grade` (`0–4`), `predicted_label`, `confidence`, `uncertainty`, `reliability_tier` (`HIGH`/`MEDIUM`/`LOW`), `probabilities_json`
- `quality_overall`, `quality_sharpness`, `quality_brightness`, `quality_contrast`, `quality_status` (`PASS`/`WARN`/`FAIL`)
- `review_status` (`PENDING`/`REVIEWED`/`REFERRED`/`CLOSED`), `verified_grade`, `follow_up`, `notes`, `reviewed_by`, `reviewed_at`, `created_by`, `created_at`

---

## 5. Routes & API Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| `GET` | `/` | Public | Redirects to `/dashboard/` if logged in, else `/api/auth/login` |
| `GET/POST` | `/api/auth/login` | Public | HTML login form or JSON JWT login (`{"username","password"}`) |
| `POST` | `/api/auth/register` | Public | Create a new `PUBLIC` user account |
| `GET/POST` | `/api/auth/logout` | Any | Clears session and returns to login |
| `GET` | `/dashboard/` | Login | Live KPI counts, 7-day volume, severity donut, recent scans |
| `GET` | `/patients/` | Login | Patient registry table with search & CSV export |
| `GET/POST` | `/patients/new` | Login | Register anonymized patient |
| `GET` | `/patients/<anon_id>` | Login | Opens latest screening for patient or starts a new one |
| `GET/POST` | `/screening/new` | Login | Upload fundus image, run quality check, predict, generate Grad-CAM |
| `GET` | `/screening/history` | Login | Full searchable screening log |
| `GET` | `/screening/<case_code>` | Login | Diagnostic result, side-by-side Grad-CAM, probabilities, review form |
| `GET` | `/screening/media/original/<file>` | Login | Serves uploaded fundus image |
| `GET` | `/screening/media/results/<file>` | Login | Serves generated Grad-CAM overlay |
| `GET` | `/reviews/` | Login | Kanban board grouped by `PENDING`, `REVIEWED`, `REFERRED`, `CLOSED` |
| `POST` | `/reviews/<case_code>` | **Admin** | Save review status, verified grade, and clinical notes |
| `GET` | `/analytics/` | Login | Real-time stats, volume, severity, confidence & agreement charts |
| `GET` | `/reports/` | Login | Reports list view |
| `GET` | `/reports/<case_code>/pdf` | Login | Downloads ReportLab PDF report |
| `GET` | `/settings` | Login | Theme toggle, model config summary, default role table |

---

## 6. Configuration (`config.py`)

| Setting | Default | Purpose |
|---|---|---|
| `SECRET_KEY` | dev fallback | Flask session signing key (override via env var in production) |
| `JWT_SECRET_KEY` | dev fallback | JWT signing key (use ≥ 32 chars in production) |
| `SQLALCHEMY_DATABASE_URI` | `sqlite:///database/screening.db` | Resolved to absolute path by `database/database.py` |
| `ALLOWED_EXTENSIONS` | `{'png', 'jpg', 'jpeg'}` | Accepted fundus image formats |
| `MAX_CONTENT_LENGTH` | `16 MB` | Max upload size |
| `MODEL_PATH` | `models/model.keras` | Path to trained Keras model |
| `IMAGE_WIDTH` / `IMAGE_HEIGHT` | `224` / `224` | Model input size |
| `HIGH_CONFIDENCE` / `MEDIUM_CONFIDENCE` | `0.90` / `0.70` | Reliability band thresholds |
| `MOCK_MODE` | `True` | Uses deterministic mock predictions when no model file is active |

---

## 7. Tech Stack (Current Environment)

The local virtual environment (`venv/`) runs **Python 3.12.10** with:
- **Web & Auth**: `Flask 3.1.3`, `Flask-CORS 6.1.0`, `Flask-JWT-Extended 4.7.4`, `Werkzeug 3.1.9`, `python-dotenv 1.2.5`
- **Database**: `Flask-SQLAlchemy 3.1.1`, `SQLAlchemy 2.1.10` (SQLite)
- **Imaging & ML**: `numpy 2.2.6` *(pinned `<2.3` for TensorFlow compatibility)*, `Pillow 13.0.0`, `opencv-python 5.1.0.95`, `tensorflow 2.22.1`, `keras 3.16.0`
- **PDF Reports**: `reportlab 5.2.0`
- **Frontend**: Vanilla HTML/CSS/JS, Jinja2, Chart.js 4.4.1 (with offline SVG chart fallbacks)

*(Note: `requirements.txt` retains the original Python 3.8 / Windows 7 pins such as `tensorflow==2.10.0`.)*

---

## 8. How to Run

### Quick Start (PowerShell)
```powershell
.\venv\Scripts\activate
python app.py
```
Open **http://127.0.0.1:5000** in your browser—it opens straight to the Dashboard with no login required.

### Fresh Setup on Windows
1. Run `.\setup.bat` to create required folders.
2. Run `.\install.bat` (Python 3.8) or create a Python 3.12 venv and install compatible packages (`numpy<2.3` if using TensorFlow 2.22.x).
3. Run `.\run.bat` to start the server.

---

## 9. Switching to a Trained Keras Model

1. Place your trained 5-class DR Keras model at `models/model.keras` (expecting `224×224×3` RGB input normalized to `[0, 1]` and outputting 5 softmax probabilities matching `Config.CLASS_NAMES`).
2. Set `MOCK_MODE = False` in [config.py](file:///c:/Users/ELCOT/Downloads/v/config.py#L41).
3. Restart `python app.py`.

---

## 10. Workflow Summary

```text
Login (admin/admin or user/user)
  → Register Anonymized Patient (/patients/new)
  → Upload Fundus Image (/screening/new)
  → Live Quality Check (blur, brightness, contrast)
  → DR Prediction + Confidence & Uncertainty + Grad-CAM Overlay
  → View Result (/screening/<case_code>) & Download PDF (/reports/<case_code>/pdf)
  → Admin Reviews & Sets Status (PENDING / REVIEWED / REFERRED / CLOSED)
  → Track Real-Time Metrics (/dashboard/ & /analytics/)
```

---

## 11. Troubleshooting & Security Notes

- **`ModuleNotFoundError: No module named 'database.database'`**: Always run `python app.py` from inside the project root (`c:\Users\ELCOT\Downloads\v`). `database`, `routes`, and `services` are local folders, **not** pip packages.
- **`np.issubdtype` `AttributeError` when importing TensorFlow**: Keep `numpy<2.3` installed (e.g., `pip install "numpy<2.3"`).
- **Production hardening**: Replace `SECRET_KEY` and `JWT_SECRET_KEY` in `config.py` using environment variables (use ≥ 32-byte keys), serve over HTTPS, and disable `MOCK_MODE`.
