from pathlib import Path
import sys

import pandas as pd
from sqlalchemy.orm import Session

sys.path.append(str(Path(__file__).resolve().parents[1] / "backend"))

from app.db import SessionLocal
from app.ml.training import train_baselines
from app.models import Match, ModelRegistry


def load_matches(db: Session) -> pd.DataFrame:
    rows = db.query(Match).all()
    payload = [
        {
            "match_date": row.match_date,
            "home_team_id": row.home_team_id,
            "away_team_id": row.away_team_id,
            "home_score": row.home_score,
            "away_score": row.away_score,
        }
        for row in rows
    ]
    return pd.DataFrame(payload)


def register_results(db: Session, results):
    for result in results:
        entry = ModelRegistry(
            name=result.model_name,
            version="v1",
            metric=result.metric,
            is_active=result.model_name == "logistic",
        )
        db.add(entry)
    db.commit()


def main():
    db = SessionLocal()
    try:
        matches = load_matches(db)
        if matches.empty:
            raise ValueError("No matches loaded")
        results = train_baselines(matches, Path("backend/models"))
        register_results(db, results)
    finally:
        db.close()


if __name__ == "__main__":
    main()
