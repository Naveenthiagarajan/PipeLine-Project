# 🚀 DataPulse AI — Data Quality & Pipeline Monitoring Platform

An enterprise-grade AI-powered platform for monitoring data pipelines, detecting quality issues, predicting failures using Machine Learning, and generating intelligent insights.

## ✨ Features

- **Real-Time Pipeline Monitoring** — Track record counts, latency, null percentages, duplicates, and schema changes
- **Data Quality Validation Engine** — Automated scoring across 5 dimensions (completeness, accuracy, consistency, timeliness, validity)
- **ML-Based Anomaly Detection** — Isolation Forest for detecting abnormal pipeline behavior, volume spikes/drops, and silent failures
- **AI-Powered Root Cause Analysis** — Intelligent explanations, incident summaries, and fix recommendations
- **Failure Prediction** — Trend-based prediction of pipeline failures with contributing factor analysis
- **Alerting System** — Real-time alerts with severity levels and acknowledgment workflow
- **Premium Dashboard** — Glass-morphism UI with real-time charts, anomaly heatmaps, and AI insights panel

## 🏗 Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌──────────────┐
│   React + Vite  │───▶│  FastAPI Backend │───▶│  PostgreSQL  │
│  Tailwind CSS   │    │   REST APIs     │    │   Database   │
│   Recharts      │    │   JWT Auth      │    └──────────────┘
└─────────────────┘    │   ML Engine     │
                       │   AI Engine     │
                       │   Scheduler     │
                       └─────────────────┘
```

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite, Tailwind CSS v4, Recharts, Lucide Icons |
| Backend | FastAPI, SQLAlchemy, Pydantic, APScheduler |
| Database | PostgreSQL (production) / SQLite (development) |
| ML | scikit-learn (Isolation Forest), NumPy, Pandas |
| Auth | JWT + bcrypt |
| Deployment | Docker, Docker Compose |

## 🚀 Quick Start

### Development Mode

**1. Start the Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**2. Start the Frontend:**
```bash
cd frontend
npm install
npm run dev
```

**3. Open** http://localhost:5173 — Register an account and explore!

### Docker Mode

```bash
docker-compose up --build
```
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 📁 Project Structure

```
DataQuality-Pipeline/
├── backend/
│   ├── app/
│   │   ├── api/          # REST API endpoints
│   │   ├── core/         # Config, security, logging
│   │   ├── ml/           # ML models (anomaly, predictor, AI)
│   │   ├── models/       # SQLAlchemy models, Pydantic schemas
│   │   ├── services/     # Business logic, data generator
│   │   └── main.py       # FastAPI application
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/   # Sidebar, shared components
│   │   ├── pages/        # Dashboard, Pipelines, Anomalies, etc.
│   │   ├── services/     # API client
│   │   └── App.jsx
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
└── README.md
```

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register user |
| POST | `/api/auth/login` | Login |
| GET | `/api/pipelines` | List pipelines |
| GET | `/api/pipelines/{id}` | Pipeline details |
| GET | `/api/dashboard/summary` | Dashboard overview |
| GET | `/api/metrics/quality` | Quality metrics |
| GET | `/api/metrics/health` | Health overview |
| GET | `/api/anomalies` | Detected anomalies |
| GET | `/api/alerts` | Alert list |
| POST | `/api/alerts/{id}/acknowledge` | Acknowledge alert |
| GET | `/api/insights` | AI insights |
| GET | `/api/predictions` | Failure predictions |
| POST | `/api/simulate/ingest` | Simulate data ingestion |

## 📊 Dashboard Pages

1. **Command Center** — KPI cards, quality trends, anomaly distribution, pipeline health, event timeline
2. **Pipelines** — Expandable pipeline cards with quality charts and run history
3. **Anomalies** — ML-detected anomalies with severity, deviation scores, and model attribution
4. **Alerts** — Alert management with acknowledge workflow
5. **AI Insights** — Root cause analysis, summaries, and recommendations
6. **Predictions** — Failure probability charts and contributing factor analysis

## 📄 License

MIT
