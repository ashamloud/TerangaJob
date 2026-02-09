from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class BaseIngestor(ABC):
    @abstractmethod
    def load(self, path: Path) -> pd.DataFrame:
        raise NotImplementedError

    @abstractmethod
    def normalize(self, frame: pd.DataFrame) -> pd.DataFrame:
        raise NotImplementedError

    def ingest(self, path: Path) -> pd.DataFrame:
        frame = self.load(path)
        return self.normalize(frame)
