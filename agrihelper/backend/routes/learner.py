"""
AgriHelper  ·  Learner routes  (crop knowledge library)
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.security import require_role
from backend.models.domain import Crop
from backend.schemas.schemas import CropListOut, CropDetailOut

router = APIRouter()

# Any authenticated role can read the crop library
_any_auth = require_role("learner", "farmer", "premium_farmer", "buyer")


@router.get("/crops", response_model=List[CropListOut])
def list_crops(db: Session = Depends(get_db), _=Depends(_any_auth)):
    """Return a brief listing of all crops in the knowledge library."""
    return db.query(Crop).all()


@router.get("/crops/{crop_id}", response_model=CropDetailOut)
def get_crop(crop_id: int, db: Session = Depends(get_db), _=Depends(_any_auth)):
    """Return full crop detail including modules, varieties, inputs, and soil types."""
    crop = db.query(Crop).filter(Crop.id == crop_id).first()
    if not crop:
        raise HTTPException(status_code=404, detail="Crop not found")
    return crop
