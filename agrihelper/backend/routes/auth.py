"""
AgriHelper  ·  Authentication routes  (register / login / me)
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.security import hash_password, verify_password, create_access_token, get_current_user
from backend.models.user import User, Role
from backend.models.domain import FarmerProfile
from backend.schemas.schemas import RegisterRequest, LoginRequest, TokenResponse, UserOut

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    """Register a new user and return a JWT."""
    # Duplicate email check
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=409, detail="Email already registered")

    # Resolve role
    role = db.query(Role).filter(Role.name == payload.role).first()
    if not role:
        raise HTTPException(status_code=400, detail="Invalid role")

    # Create user
    user = User(
        full_name=payload.full_name,
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role_id=role.id,
        phone=payload.phone,
        location=payload.location,
    )
    db.add(user)
    db.flush()  # get user.id before committing

    # Create farmer profile for farmer roles
    if payload.role in ("farmer", "premium_farmer"):
        if not payload.crop_name:
            raise HTTPException(status_code=422, detail="crop_name required for farmer registration")
        profile = FarmerProfile(
            user_id=user.id,
            crop_name=payload.crop_name,
            crop_variety=payload.crop_variety,
            land_area_acres=payload.land_area_acres,
            sowing_date=payload.sowing_date,
            expected_harvest_date=payload.expected_harvest_date,
        )
        db.add(profile)

    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.id), "role": role.name})
    return TokenResponse(
        access_token=token,
        role=role.name,
        user_id=user.id,
        full_name=user.full_name,
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate and return a JWT."""
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account deactivated")

    token = create_access_token({"sub": str(user.id), "role": user.role.name})
    return TokenResponse(
        access_token=token,
        role=user.role.name,
        user_id=user.id,
        full_name=user.full_name,
    )


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    """Return the authenticated user's profile."""
    return UserOut(
        id=current_user.id,
        full_name=current_user.full_name,
        email=current_user.email,
        role=current_user.role.name,
        phone=current_user.phone,
        location=current_user.location,
        created_at=current_user.created_at,
    )
