# CyberShield AI

An AI-powered full-stack cybersecurity platform for phishing URL detection, real-time threat monitoring, security alerts, and admin management.

![Tech Stack](https://img.shields.io/badge/React-18-blue) ![Flask](https://img.shields.io/badge/Flask-3.0-green) ![MySQL](https://img.shields.io/badge/MySQL-8.0-orange) ![ML](https://img.shields.io/badge/scikit--learn-1.5-purple)

## Features

- **Phishing URL Detection** — ML-powered URL analysis (Safe / Suspicious / Phishing)
- **Secure Authentication** — JWT, bcrypt, rate limiting, account lockout
- **Threat Monitoring Dashboard** — Real-time metrics and Chart.js visualizations
- **Security Alerts** — Automated alerts for phishing, failed logins, suspicious activity
- **Admin Panel** — User management, scan overview, block users, reports
- **PDF Reports** — Downloadable security reports with scan history and recommendations

## Project Structure

```
CyberShieldAI/
├── frontend/          # React + Vite + Tailwind CSS
├── backend/           # Python Flask API
├── database/          # MySQL schema and sample data
├── ml_model/          # ML training script and model file
└── docs/              # API docs and deployment guide
```

## Prerequisites

- **Node.js** 18+
- **Python** 3.10+
- **MySQL** 8.0+

## Quick Start

### 1. Clone and Setup Database

```bash
# Create MySQL database
mysql -u root -p < database/schema.sql

# Optional: load sample data (admin is auto-seeded by backend)
mysql -u root -p < database/sample_data.sql
```

### 2. Train ML Model

```bash
cd ml_model
pip install scikit-learn pandas numpy joblib
python train_model.py
```

This creates `ml_model/phishing_model.pkl`.

### 3. Backend Setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Edit .env with your MySQL credentials
```

Edit `.env`:
```
DATABASE_URL=mysql+pymysql://root:yourpassword@localhost:3306/cybershield_ai
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret
```

Start the backend:
```bash
python app.py
```

Backend runs at `http://localhost:5000`

**Default Admin:** `admin@cybershield.ai` / `Admin@123456`

### 4. Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Frontend runs at `http://localhost:5173`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | User registration |
| POST | `/api/auth/login` | User login (JWT) |
| GET | `/api/auth/profile` | Get user profile |
| POST | `/api/phishing/check` | Scan URL for phishing |
| GET | `/api/phishing/history` | Scan history |
| GET | `/api/dashboard/stats` | Dashboard metrics |
| GET | `/api/dashboard/charts` | Chart data |
| GET | `/api/alerts` | List alerts |
| PUT | `/api/alerts/:id` | Update alert status |
| GET | `/api/admin/users` | List all users (admin) |
| DELETE | `/api/admin/users/:id` | Delete user (admin) |
| GET | `/api/admin/scans` | All scans (admin) |
| GET | `/api/admin/reports/generate` | Download PDF report |

See [docs/API.md](docs/API.md) for full API documentation.

## Security Features

- Password hashing with bcrypt (cost factor 12)
- Strong password validation (uppercase, lowercase, number, special char)
- JWT authentication with configurable expiry
- Rate limiting (5 login attempts/minute, 10 registrations/hour)
- Account lockout after 5 failed login attempts (30 min)
- Role-based access control (Admin / User)
- CORS protection

## ML Model

Trained on the **[Kaggle Phishing Website Detection Dataset](https://www.kaggle.com/datasets/arnavs19/phishing-websites-dataset)** (`dataset_small.csv` — 58,645 samples, 111 features).

```bash
cd ml_model
# Place dataset_small.csv in data/ (see data/README.md)
python train_model.py
```

- **No static/synthetic URL lists** — features loaded directly from the CSV
- Uses **98 URL-extractable features** for training (aligned with live URL scanning)
- Binary labels: `0` = Legitimate (Safe), `1` = Phishing
- Live scans map probabilities to Safe / Suspicious / Phishing via thresholds

## Pages

| Page | Route | Access |
|------|-------|--------|
| Landing | `/` | Public |
| Login | `/login` | Public |
| Register | `/register` | Public |
| Dashboard | `/dashboard` | Authenticated |
| URL Scanner | `/scanner` | Authenticated |
| Threat Monitoring | `/monitoring` | Authenticated |
| Alerts | `/alerts` | Authenticated |
| Reports | `/reports` | Authenticated |
| Admin Panel | `/admin` | Admin only |

## Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for production deployment with Nginx, Gunicorn, and SSL.

## License

MIT License
