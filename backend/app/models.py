from datetime import date

from sqlalchemy import Boolean, Column, Date, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from app.db import Base


class Team(Base):
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), unique=True, nullable=False)
    country = Column(String(80))

    home_matches = relationship("Match", foreign_keys="Match.home_team_id")
    away_matches = relationship("Match", foreign_keys="Match.away_team_id")


class Player(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    team_id = Column(Integer, ForeignKey("teams.id"))
    position = Column(String(60))
    rating = Column(Float)

    team = relationship("Team")


class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True)
    match_date = Column(Date, nullable=False)
    competition = Column(String(120))
    season = Column(String(40))
    home_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    away_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    home_score = Column(Integer)
    away_score = Column(Integer)
    status = Column(String(40), default="scheduled")

    home_team = relationship("Team", foreign_keys=[home_team_id])
    away_team = relationship("Team", foreign_keys=[away_team_id])

    __table_args__ = (UniqueConstraint("match_date", "home_team_id", "away_team_id", name="uq_match"),)


class Odds(Base):
    __tablename__ = "odds"

    id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    bookmaker = Column(String(80))
    home_win = Column(Float)
    draw = Column(Float)
    away_win = Column(Float)
    over_2_5 = Column(Float)
    under_2_5 = Column(Float)
    btts_yes = Column(Float)
    btts_no = Column(Float)

    match = relationship("Match")


class Injury(Base):
    __tablename__ = "injuries"

    id = Column(Integer, primary_key=True)
    player_id = Column(Integer, ForeignKey("players.id"))
    status = Column(String(80))
    start_date = Column(Date)
    end_date = Column(Date)

    player = relationship("Player")


class Transfer(Base):
    __tablename__ = "transfers"

    id = Column(Integer, primary_key=True)
    player_id = Column(Integer, ForeignKey("players.id"))
    from_team_id = Column(Integer, ForeignKey("teams.id"))
    to_team_id = Column(Integer, ForeignKey("teams.id"))
    fee = Column(Float)
    transfer_date = Column(Date)

    player = relationship("Player", foreign_keys=[player_id])


class FeatureSnapshot(Base):
    __tablename__ = "feature_snapshots"

    id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    feature_key = Column(String(120), nullable=False)
    feature_value = Column(Float, nullable=False)


class ModelRegistry(Base):
    __tablename__ = "model_registry"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False)
    version = Column(String(40), nullable=False)
    metric = Column(Float)
    trained_on = Column(Date, default=date.today)
    is_active = Column(Boolean, default=False)

    __table_args__ = (UniqueConstraint("name", "version", name="uq_model_version"),)


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    model_id = Column(Integer, ForeignKey("model_registry.id"), nullable=False)
    home_win = Column(Float)
    draw = Column(Float)
    away_win = Column(Float)
    over_2_5 = Column(Float)
    under_2_5 = Column(Float)
    btts_yes = Column(Float)
    btts_no = Column(Float)
    created_at = Column(Date, default=date.today)

    model = relationship("ModelRegistry")
