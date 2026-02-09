from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import log_loss
from sklearn.model_selection import train_test_split

from app.features import FEATURE_COLUMNS, build_feature_set
from app.ml.baselines import build_models


@dataclass
class TrainingResult:
    model_name: str
    metric: float
    model_path: Path


def _build_target(features: pd.DataFrame) -> pd.Series:
    return pd.Series(
        np.select(
            [features["home_score"] > features["away_score"], features["home_score"] == features["away_score"]],
            [0, 1],
            default=2,
        )
    )


def train_baselines(matches: pd.DataFrame, model_dir: Path) -> list[TrainingResult]:
    model_dir.mkdir(parents=True, exist_ok=True)
    features = build_feature_set(matches)
    target = _build_target(features)
    x_train, x_test, y_train, y_test = train_test_split(
        features[FEATURE_COLUMNS],
        target,
        test_size=0.2,
        random_state=42,
        stratify=target if target.nunique() > 1 else None,
    )

    models = build_models()
    results: list[TrainingResult] = []
    class_labels = ["home_win", "draw", "away_win"]

    for name, model in {"logistic": models.logistic, "random_forest": models.random_forest}.items():
        model.fit(x_train, y_train)
        probas = model.predict_proba(x_test)
        metric = float(log_loss(y_test, probas, labels=[0, 1, 2]))
        model_path = model_dir / f"{name}.joblib"
        joblib.dump(
            {"model": model, "feature_columns": FEATURE_COLUMNS, "class_labels": class_labels},
            model_path,
        )
        results.append(TrainingResult(model_name=name, metric=metric, model_path=model_path))
    return results
