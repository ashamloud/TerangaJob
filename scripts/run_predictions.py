from pathlib import Path
import sys

import pandas as pd
from sqlalchemy.orm import Session

sys.path.append(str(Path(__file__).resolve().parents[1] / "backend"))

from app.db import SessionLocal
from app.features import FEATURE_COLUMNS, build_feature_set
from app.ml.predict import compute_market_probs, predict_proba
from app.models import FeatureSnapshot, Match, ModelRegistry, Prediction


def load_features(db: Session) -> pd.DataFrame:
    rows = db.query(Match).all()
    payload = [
        {
            "match_id": row.id,
            "match_date": row.match_date,
            "home_team_id": row.home_team_id,
            "away_team_id": row.away_team_id,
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


def upsert_features(db: Session, match_id: int, features: dict[str, float]):
    db.query(FeatureSnapshot).filter(FeatureSnapshot.match_id == match_id).delete()
    for key, value in features.items():
        db.add(FeatureSnapshot(match_id=match_id, feature_key=key, feature_value=float(value)))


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

        for (_, row), (_, prob_row) in zip(features.iterrows(), probs.iterrows(), strict=False):
            match_id = int(row["match_id"])
            market_probs = compute_market_probs(row["home_attack_form"], row["away_attack_form"])

            db.query(Prediction).filter(
                Prediction.match_id == match_id, Prediction.model_id == model_entry.id
            ).delete()

            prediction = Prediction(
                match_id=match_id,
                model_id=model_entry.id,
                home_win=float(prob_row.get("home_win", 0.0)),
                draw=float(prob_row.get("draw", 0.0)),
                away_win=float(prob_row.get("away_win", 0.0)),
                over_2_5=market_probs["over_2_5"],
                under_2_5=market_probs["under_2_5"],
                btts_yes=market_probs["btts_yes"],
                btts_no=market_probs["btts_no"],
            )
            db.add(prediction)

            feature_payload = {key: float(row[key]) for key in FEATURE_COLUMNS}
            upsert_features(db, match_id, feature_payload)

        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    main()
