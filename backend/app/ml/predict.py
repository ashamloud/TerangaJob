from pathlib import Path

import joblib
import pandas as pd


def load_model(model_path: Path):
    payload = joblib.load(model_path)
    return payload["model"], payload["feature_columns"]


def predict_proba(model_path: Path, features: pd.DataFrame) -> pd.Series:
    model, columns = load_model(model_path)
    return pd.Series(model.predict_proba(features[columns])[:, 1])
