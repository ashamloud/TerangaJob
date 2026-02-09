from sqlalchemy.orm import Session

from app import models


def register_models(db: Session, results: list[dict]):
    for result in results:
        entry = models.ModelRegistry(
            name=result["name"],
            version=result["version"],
            metric=result.get("metric"),
            is_active=result.get("is_active", False),
        )
        db.add(entry)
    db.commit()
