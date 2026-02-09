from dataclasses import dataclass

import pandas as pd


@dataclass
class FeatureConfig:
    window: int = 5


def add_form_features(matches: pd.DataFrame, config: FeatureConfig) -> pd.DataFrame:
    matches = matches.sort_values("match_date")
    matches["home_form"] = matches["home_score"].rolling(config.window, min_periods=1).mean()
    matches["away_form"] = matches["away_score"].rolling(config.window, min_periods=1).mean()
    return matches


def add_home_away_split(matches: pd.DataFrame) -> pd.DataFrame:
    matches["home_advantage"] = matches["home_score"] - matches["away_score"]
    return matches


def build_feature_set(matches: pd.DataFrame, config: FeatureConfig | None = None) -> pd.DataFrame:
    config = config or FeatureConfig()
    frame = add_form_features(matches, config)
    frame = add_home_away_split(frame)
    return frame
