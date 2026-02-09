# TerangaMatch Prediction Platform

TerangaMatch is a production-ready scaffold for football match prediction workflows. It ships a FastAPI + PostgreSQL backend with modular ingestion, feature engineering, and ML training pipelines, alongside a Tailwind-powered HTML dashboard that consumes the API.

## Repository Layout

- `backend/`: FastAPI service, ingestion modules, feature engineering, and ML pipeline.
- `frontend/`: Static dashboard (HTML + Tailwind) for predictions and model status.
- `migrations/`: PostgreSQL schema SQL.
- `scripts/`: Cron-ready ingestion/training/prediction runners.
- `data/`: Sample datasets for local smoke testing.
- `docs/`: Detailed setup documentation.

## Quick Start

1. Start PostgreSQL:

```bash
docker-compose up -d
```

2. Install backend dependencies:

```bash
cd backend
pip install -r requirements.txt
```

3. Apply schema:

```bash
psql postgresql://teranga:teranga@localhost:5432/teranga -f migrations/001_init.sql
```

4. Load sample data and train models:

```bash
python scripts/run_ingestion.py
python scripts/run_training.py
python scripts/run_predictions.py
```

5. Run the API:

```bash
uvicorn app.main:app --reload --app-dir backend
```

6. Open `frontend/index.html` and set the API base URL to the FastAPI host.

## Data Ingestion

The ingestion layer provides CSV loaders for:

- Football-Data match results
- FBref-style team metrics
- Transfermarkt-style transfer records
- Kaggle player ratings

Implement new loaders by extending `BaseIngestor` in `backend/app/ingestion`.

## Feature Engineering

Feature generation lives in `backend/app/features.py` and currently includes:

- Rolling attack/defense form features
- Home/away advantage metrics
- Fatigue indicators and squad-strength proxy

Extend `build_feature_set` with player impact or contextual factors as needed.

## ML Pipeline

Baseline models:

- Logistic Regression
- Random Forest
- Poisson goal distribution helper

Model artifacts are stored in `backend/models`. The registry table tracks metrics and active models.

## Deployment

### Frontend (Netlify/Vercel)

The dashboard is static and can be deployed directly from `frontend/`.

- Netlify uses `netlify.toml` with `publish = "frontend"`.
- Vercel uses `vercel.json` with `outputDirectory = "frontend"`.

### Backend

Deploy the FastAPI service to your preferred platform (Render, Fly.io, ECS, etc.) and update the frontend API base URL.

## Environment

Copy `.env.example` to `.env` to override defaults:

```bash
DATABASE_URL=postgresql+psycopg2://teranga:teranga@localhost:5432/teranga
API_KEY=
MODEL_DIR=./backend/models
```
