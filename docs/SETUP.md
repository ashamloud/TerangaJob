# TerangaMatch Setup

## Backend

1. Install Python dependencies:

```bash
cd backend
pip install -r requirements.txt
```

2. Start PostgreSQL:

```bash
docker-compose up -d
```

3. Apply schema:

```bash
psql postgresql://teranga:teranga@localhost:5432/teranga -f migrations/001_init.sql
```

4. Run ingestion and training:

```bash
python scripts/run_ingestion.py
python scripts/run_training.py
python scripts/run_predictions.py
```

5. Start the API:

```bash
uvicorn app.main:app --reload --app-dir backend
```

## Frontend

Open `frontend/index.html` or deploy the `frontend` folder to Netlify/Vercel.
