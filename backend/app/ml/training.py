from dataclasses import dataclass
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import log_loss
from sklearn.model_selection import train_test_split

from app.features import build_feature_set
from app.ml.baselines import build_models


@dataclass
class TrainingResult:
    model_name: str
    metric: float
    model_path: Path


def train_baselines(matches: pd.DataFrame, model_dir: Path) -> list[TrainingResult]:
    model_dir.mkdir(parents=True, exist_ok=True)
    features = build_feature_set(matches)
    target = (features["home_score"] > features["away_score"]).astype(int)
    feature_columns = ["home_form", "away_form", "home_advantage"]
    x_train, x_test, y_train, y_test = train_test_split(features[feature_columns], target, test_size=0.2, random_state=42)

    models = build_models()
    results: list[TrainingResult] = []

    for name, model in {"logistic": models.logistic, "random_forest": models.random_forest}.items():
        model.fit(x_train, y_train)
        probas = model.predict_proba(x_test)[:, 1]
        metric = float(log_loss(y_test, probas))
        model_path = model_dir / f"{name}.joblib"
        joblib.dump({"model": model, "feature_columns": feature_columns}, model_path)
        results.append(TrainingResult(model_name=name, metric=metric, model_path=model_path))
    return results
