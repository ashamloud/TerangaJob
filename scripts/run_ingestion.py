from pathlib import Path
import sys

import pandas as pd
from sqlalchemy.orm import Session

sys.path.append(str(Path(__file__).resolve().parents[1] / "backend"))

from app.db import SessionLocal
from app.ingestion.csv_loaders import FootballDataIngestor
from app.models import Match, Team


def upsert_team(db: Session, name: str) -> Team:
    team = db.query(Team).filter(Team.name == name).first()
    if team:
        return team
    team = Team(name=name)
    db.add(team)
    db.flush()
    return team


def main():
    sample_path = Path("data/sample_matches.csv")
    if not sample_path.exists():
        raise FileNotFoundError("Provide data/sample_matches.csv")

    ingestor = FootballDataIngestor()
    frame = ingestor.ingest(sample_path)

    db = SessionLocal()
    try:
        for _, row in frame.iterrows():
            home = upsert_team(db, row["home_team"])
            away = upsert_team(db, row["away_team"])
            match_date = pd.to_datetime(row["match_date"]).date()
            existing = (
                db.query(Match)
                .filter(
                    Match.match_date == match_date,
                    Match.home_team_id == home.id,
                    Match.away_team_id == away.id,
                )
                .first()
            )
            if existing:
                existing.home_score = int(row["home_score"])
                existing.away_score = int(row["away_score"])
                existing.competition = row.get("competition")
                existing.season = row.get("season")
                existing.status = "finished"
                continue
            match = Match(
                match_date=match_date,
                home_team_id=home.id,
                away_team_id=away.id,
                home_score=int(row["home_score"]),
                away_score=int(row["away_score"]),
                competition=row.get("competition"),
                season=row.get("season"),
                status="finished",
            )
            db.add(match)
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    main()
