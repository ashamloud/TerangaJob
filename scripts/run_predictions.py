from pathlib import Path
import sys

import pandas as pd
from sqlalchemy.orm import Session

sys.path.append(str(Path(__file__).resolve().parents[1] / "backend"))

from app.db import SessionLocal
from app.features import build_feature_set
from app.ml.predict import predict_proba
from app.models import Match, ModelRegistry, Prediction


def load_features(db: Session) -> pd.DataFrame:
    rows = db.query(Match).all()
    payload = [
        {
            "match_id": row.id,
            "match_date": row.match_date,
            "home_score": row.home_score,
            "away_score": row.away_score,
        }
        for row in rows
    ]
    raw = pd.DataFrame(payload)
    if raw.empty:
        return raw
    features = build_feature_set(raw)
    features["match_id"] = raw["match_id"].values
    return features


def main():
    db = SessionLocal()
    try:
        model_entry = db.query(ModelRegistry).filter(ModelRegistry.is_active.is_(True)).first()
        if not model_entry:
            raise ValueError("No active model")
        features = load_features(db)
        if features.empty:
            raise ValueError("No matches available")
        model_path = Path("backend/models") / f"{model_entry.name}.joblib"
        probs = predict_proba(model_path, features)
        for match_id, prob in zip(features["match_id"], probs, strict=False):
            prediction = Prediction(match_id=match_id, model_id=model_entry.id, home_win=float(prob))
            db.add(prediction)
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    main()
