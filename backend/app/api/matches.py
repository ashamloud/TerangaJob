from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models, schemas
from app.db import get_db

router = APIRouter(prefix="/matches", tags=["matches"])


@router.get("/", response_model=schemas.MatchesResponse)
def list_matches(db: Session = Depends(get_db)):
    matches = db.query(models.Match).order_by(models.Match.match_date.desc()).limit(50).all()
    items: list[schemas.MatchWithPrediction] = []
    for match in matches:
        prediction = (
            db.query(models.Prediction)
            .filter(models.Prediction.match_id == match.id)
            .order_by(models.Prediction.created_at.desc())
            .first()
        )
        features = db.query(models.FeatureSnapshot).filter(models.FeatureSnapshot.match_id == match.id).all()
        items.append(schemas.MatchWithPrediction(match=match, prediction=prediction, features=features))
    return schemas.MatchesResponse(items=items)
