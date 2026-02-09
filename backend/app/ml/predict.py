from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from app.ml.baselines import poisson_goal_probs


def load_model(model_path: Path):
    payload = joblib.load(model_path)
    return payload["model"], payload["feature_columns"], payload.get("class_labels")


def predict_proba(model_path: Path, features: pd.DataFrame) -> pd.DataFrame:
    model, columns, class_labels = load_model(model_path)
    probas = model.predict_proba(features[columns])
    labels = class_labels or [str(label) for label in model.classes_]
    return pd.DataFrame(probas, columns=labels)


def compute_market_probs(home_attack: float, away_attack: float, max_goals: int = 5) -> dict[str, float]:
    home_lambda = max(home_attack, 0.2)
    away_lambda = max(away_attack, 0.2)
    matrix = poisson_goal_probs(home_lambda, away_lambda, max_goals=max_goals)
    over_mask = np.add.outer(np.arange(0, max_goals + 1), np.arange(0, max_goals + 1)) > 2
    under_mask = ~over_mask
    btts_mask = (np.arange(0, max_goals + 1)[:, None] > 0) & (np.arange(0, max_goals + 1)[None, :] > 0)
    return {
        "over_2_5": float(matrix[over_mask].sum()),
        "under_2_5": float(matrix[under_mask].sum()),
        "btts_yes": float(matrix[btts_mask].sum()),
        "btts_no": float(matrix[~btts_mask].sum()),
    }
