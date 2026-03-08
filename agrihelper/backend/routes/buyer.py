"""
AgriHelper  ·  Buyer routes  (listing CRUD)
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.security import require_role
from backend.models.user import User
from backend.models.domain import BuyerListing
from backend.schemas.schemas import BuyerListingCreate, BuyerListingOut

router = APIRouter()
_buyer_only = require_role("buyer")


@router.get("/listings", response_model=List[BuyerListingOut])
def my_listings(
    current_user: User = Depends(_buyer_only),
    db: Session = Depends(get_db),
):
    listings = db.query(BuyerListing).filter(BuyerListing.buyer_id == current_user.id).order_by(BuyerListing.created_at.desc()).all()
    return _serialize_listings(listings)


@router.post("/listings", response_model=BuyerListingOut, status_code=201)
def create_listing(
    payload: BuyerListingCreate,
    current_user: User = Depends(_buyer_only),
    db: Session = Depends(get_db),
):
    listing = BuyerListing(buyer_id=current_user.id, **payload.model_dump())
    db.add(listing)
    db.commit()
    db.refresh(listing)
    return _serialize_listing(listing)


@router.patch("/listings/{listing_id}", response_model=BuyerListingOut)
def update_listing(
    listing_id: int,
    payload: BuyerListingCreate,
    current_user: User = Depends(_buyer_only),
    db: Session = Depends(get_db),
):
    listing = db.query(BuyerListing).filter(
        BuyerListing.id == listing_id,
        BuyerListing.buyer_id == current_user.id,
    ).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(listing, k, v)
    db.commit()
    db.refresh(listing)
    return _serialize_listing(listing)


@router.delete("/listings/{listing_id}", status_code=204)
def delete_listing(
    listing_id: int,
    current_user: User = Depends(_buyer_only),
    db: Session = Depends(get_db),
):
    listing = db.query(BuyerListing).filter(
        BuyerListing.id == listing_id,
        BuyerListing.buyer_id == current_user.id,
    ).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    db.delete(listing)
    db.commit()


# ── Helpers ────────────────────────────────────────────────────────────
def _serialize_listing(l: BuyerListing) -> BuyerListingOut:
    return BuyerListingOut(
        id=l.id,
        buyer_id=l.buyer_id,
        buyer_name=l.buyer.full_name,
        buyer_email=l.buyer.email,
        buyer_phone=l.buyer.phone,
        crop_name=l.crop_name,
        variety=l.variety,
        quantity_kg=float(l.quantity_kg),
        max_price_per_kg=float(l.max_price_per_kg) if l.max_price_per_kg else None,
        location=l.location,
        quality_notes=l.quality_notes,
        is_active=l.is_active,
        created_at=l.created_at,
    )


def _serialize_listings(listings) -> List[BuyerListingOut]:
    return [_serialize_listing(l) for l in listings]
