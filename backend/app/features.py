from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class FeatureConfig:
    window: int = 5
    default_attack: float = 1.0
    default_defense: float = 1.0
    default_points: float = 0.0
    default_fatigue_days: float = 7.0


FEATURE_COLUMNS = [
    "home_attack_form",
    "home_defense_form",
    "away_attack_form",
    "away_defense_form",
    "home_points_form",
    "away_points_form",
    "home_fatigue_days",
    "away_fatigue_days",
    "form_diff",
    "goal_diff_form",
    "home_advantage",
    "squad_strength_diff",
]


def _build_team_rollups(matches: pd.DataFrame, config: FeatureConfig) -> pd.DataFrame:
    frame = matches.copy()
    frame = frame.sort_values("match_date").reset_index(drop=True)
    frame["match_id"] = frame.index
    frame["match_date"] = pd.to_datetime(frame["match_date"])

    home = frame.assign(
        team_id=frame["home_team_id"],
        goals_for=frame["home_score"],
        goals_against=frame["away_score"],
        is_home=True,
    )
    away = frame.assign(
        team_id=frame["away_team_id"],
        goals_for=frame["away_score"],
        goals_against=frame["home_score"],
        is_home=False,
    )
    long = pd.concat([home, away], ignore_index=True)
    long = long.sort_values(["team_id", "match_date"])
    long["goals_for"] = long["goals_for"].fillna(0)
    long["goals_against"] = long["goals_against"].fillna(0)

    long["points"] = np.select(
        [long["goals_for"] > long["goals_against"], long["goals_for"] == long["goals_against"]],
        [3, 1],
        default=0,
    )

    grouped = long.groupby("team_id")
    long["attack_form"] = grouped["goals_for"].rolling(config.window, min_periods=1).mean().shift(1)
    long["defense_form"] = grouped["goals_against"].rolling(config.window, min_periods=1).mean().shift(1)
    long["points_form"] = grouped["points"].rolling(config.window, min_periods=1).mean().shift(1)
    long["last_match_date"] = grouped["match_date"].shift(1)
    long["fatigue_days"] = (long["match_date"] - long["last_match_date"]).dt.days

    home_roll = long[long["is_home"]].copy()
    away_roll = long[~long["is_home"]].copy()

    home_roll = home_roll.rename(
        columns={
            "attack_form": "home_attack_form",
            "defense_form": "home_defense_form",
            "points_form": "home_points_form",
            "fatigue_days": "home_fatigue_days",
        }
    )
    away_roll = away_roll.rename(
        columns={
            "attack_form": "away_attack_form",
            "defense_form": "away_defense_form",
            "points_form": "away_points_form",
            "fatigue_days": "away_fatigue_days",
        }
    )

    merged = frame.merge(
        home_roll[["match_id", "home_attack_form", "home_defense_form", "home_points_form", "home_fatigue_days"]],
        on="match_id",
        how="left",
    ).merge(
        away_roll[["match_id", "away_attack_form", "away_defense_form", "away_points_form", "away_fatigue_days"]],
        on="match_id",
        how="left",
    )

    return merged


def add_form_features(matches: pd.DataFrame, config: FeatureConfig) -> pd.DataFrame:
    if {"home_team_id", "away_team_id"}.issubset(matches.columns):
        frame = _build_team_rollups(matches, config)
    else:
        frame = matches.sort_values("match_date").copy()
        frame["home_attack_form"] = frame["home_score"].rolling(config.window, min_periods=1).mean().shift(1)
        frame["away_attack_form"] = frame["away_score"].rolling(config.window, min_periods=1).mean().shift(1)
        frame["home_defense_form"] = frame["away_score"].rolling(config.window, min_periods=1).mean().shift(1)
        frame["away_defense_form"] = frame["home_score"].rolling(config.window, min_periods=1).mean().shift(1)
        frame["home_points_form"] = 0.0
        frame["away_points_form"] = 0.0
        frame["home_fatigue_days"] = config.default_fatigue_days
        frame["away_fatigue_days"] = config.default_fatigue_days

    frame["home_attack_form"] = frame["home_attack_form"].fillna(config.default_attack)
    frame["away_attack_form"] = frame["away_attack_form"].fillna(config.default_attack)
    frame["home_defense_form"] = frame["home_defense_form"].fillna(config.default_defense)
    frame["away_defense_form"] = frame["away_defense_form"].fillna(config.default_defense)
    frame["home_points_form"] = frame["home_points_form"].fillna(config.default_points)
    frame["away_points_form"] = frame["away_points_form"].fillna(config.default_points)
    frame["home_fatigue_days"] = frame["home_fatigue_days"].fillna(config.default_fatigue_days)
    frame["away_fatigue_days"] = frame["away_fatigue_days"].fillna(config.default_fatigue_days)
    return frame


def add_home_away_split(matches: pd.DataFrame) -> pd.DataFrame:
    matches["form_diff"] = matches["home_points_form"] - matches["away_points_form"]
    matches["goal_diff_form"] = matches["home_attack_form"] - matches["away_attack_form"]
    matches["home_advantage"] = matches["home_attack_form"] - matches["away_defense_form"]
    matches["squad_strength_diff"] = (
        matches["home_attack_form"] - matches["home_defense_form"]
    ) - (matches["away_attack_form"] - matches["away_defense_form"])
    return matches


def build_feature_set(matches: pd.DataFrame, config: FeatureConfig | None = None) -> pd.DataFrame:
    config = config or FeatureConfig()
    frame = add_form_features(matches, config)
    frame = add_home_away_split(frame)
    return frame
