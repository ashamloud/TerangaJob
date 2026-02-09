from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models, schemas
from app.db import get_db

router = APIRouter(prefix="/models", tags=["models"])


@router.get("/status", response_model=list[schemas.ModelStatus])
def model_status(db: Session = Depends(get_db)):
    return db.query(models.ModelRegistry).order_by(models.ModelRegistry.trained_on.desc()).all()
