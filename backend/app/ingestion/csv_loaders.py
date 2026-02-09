from pathlib import Path

import pandas as pd

from app.ingestion.base import BaseIngestor


class FootballDataIngestor(BaseIngestor):
    def load(self, path: Path) -> pd.DataFrame:
        return pd.read_csv(path)

    def normalize(self, frame: pd.DataFrame) -> pd.DataFrame:
        mapping = {
            "Date": "match_date",
            "HomeTeam": "home_team",
            "AwayTeam": "away_team",
            "FTHG": "home_score",
            "FTAG": "away_score",
        }
        return frame.rename(columns=mapping)


class FBRefIngestor(BaseIngestor):
    def load(self, path: Path) -> pd.DataFrame:
        return pd.read_csv(path)

    def normalize(self, frame: pd.DataFrame) -> pd.DataFrame:
        return frame.rename(columns={"Squad": "team", "GF": "goals_for", "GA": "goals_against"})


class TransfermarktIngestor(BaseIngestor):
    def load(self, path: Path) -> pd.DataFrame:
        return pd.read_csv(path)

    def normalize(self, frame: pd.DataFrame) -> pd.DataFrame:
        return frame.rename(columns={"player": "name", "from": "from_team", "to": "to_team"})


class KaggleRatingsIngestor(BaseIngestor):
    def load(self, path: Path) -> pd.DataFrame:
        return pd.read_csv(path)

    def normalize(self, frame: pd.DataFrame) -> pd.DataFrame:
        return frame.rename(columns={"player_name": "name", "overall": "rating"})
