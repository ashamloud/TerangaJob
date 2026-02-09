from datetime import date
from typing import List

from pydantic import BaseModel, Field


class TeamBase(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class MatchBase(BaseModel):
    id: int
    match_date: date
    competition: str | None
    season: str | None
    home_team: TeamBase
    away_team: TeamBase
    home_score: int | None
    away_score: int | None
    status: str

    class Config:
        from_attributes = True


class PredictionBase(BaseModel):
    match_id: int
    home_win: float | None
    draw: float | None
    away_win: float | None
    over_2_5: float | None
    under_2_5: float | None
    btts_yes: float | None
    btts_no: float | None

    class Config:
        from_attributes = True


class FeatureSnapshotBase(BaseModel):
    feature_key: str
    feature_value: float

    class Config:
        from_attributes = True


class MatchWithPrediction(BaseModel):
    match: MatchBase
    prediction: PredictionBase | None
    features: List[FeatureSnapshotBase] = Field(default_factory=list)


class MatchesResponse(BaseModel):
    items: List[MatchWithPrediction]


class ModelStatus(BaseModel):
    name: str
    version: str
    metric: float | None
    is_active: bool

    class Config:
        from_attributes = True
