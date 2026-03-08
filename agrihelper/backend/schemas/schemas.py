"""
AgriHelper  ·  Pydantic request/response schemas
"""
from __future__ import annotations
from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, field_validator


# ─── Auth ────────────────────────────────────────────────────────────────
class RegisterRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    role: str                       # learner | farmer | premium_farmer | buyer
    phone: Optional[str] = None
    location: Optional[str] = None
    # Farmer-specific (optional at registration, required for farmer roles)
    crop_name: Optional[str] = None
    crop_variety: Optional[str] = None
    land_area_acres: Optional[float] = None
    sowing_date: Optional[date] = None
    expected_harvest_date: Optional[date] = None

    @field_validator("role")
    @classmethod
    def validate_role(cls, v):
        allowed = {"learner", "farmer", "premium_farmer", "buyer"}
        if v not in allowed:
            raise ValueError(f"role must be one of {allowed}")
        return v


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    user_id: int
    full_name: str


class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    phone: Optional[str]
    location: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Crops ──────────────────────────────────────────────────────────────
class CropVarietyOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    class Config: from_attributes = True


class CropSoilTypeOut(BaseModel):
    id: int
    soil_type: str
    notes: Optional[str]
    class Config: from_attributes = True


class CropInputOut(BaseModel):
    id: int
    input_type: str
    name: str
    dosage: Optional[str]
    notes: Optional[str]
    class Config: from_attributes = True


class CropModuleOut(BaseModel):
    id: int
    chapter_no: int
    title: str
    content: str
    class Config: from_attributes = True


class CropListOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    growth_timeline: Optional[str]
    class Config: from_attributes = True


class CropDetailOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    growth_timeline: Optional[str]
    varieties: List[CropVarietyOut] = []
    soil_types: List[CropSoilTypeOut] = []
    inputs: List[CropInputOut] = []
    modules: List[CropModuleOut] = []
    class Config: from_attributes = True


# ─── Farmer Profile ──────────────────────────────────────────────────────
class FarmerProfileOut(BaseModel):
    crop_name: str
    crop_variety: Optional[str]
    land_area_acres: Optional[float]
    sowing_date: Optional[date]
    expected_harvest_date: Optional[date]
    notes: Optional[str]
    class Config: from_attributes = True


class FarmerProfileUpdate(BaseModel):
    crop_name: Optional[str]
    crop_variety: Optional[str]
    land_area_acres: Optional[float]
    sowing_date: Optional[date]
    expected_harvest_date: Optional[date]
    notes: Optional[str]


# ─── Expenses ────────────────────────────────────────────────────────────
class ExpenseCreate(BaseModel):
    category_id: int
    item_name: str
    quantity: Optional[float] = None
    unit: Optional[str] = None
    unit_price: float
    purchase_date: date
    notes: Optional[str] = None


class ExpenseOut(BaseModel):
    id: int
    category_id: int
    category_name: str
    item_name: str
    quantity: Optional[float]
    unit: Optional[str]
    unit_price: float
    total_amount: float
    purchase_date: date
    notes: Optional[str]
    created_at: datetime
    class Config: from_attributes = True


# ─── Expected Returns ────────────────────────────────────────────────────
class ExpectedReturnUpsert(BaseModel):
    expected_yield_kg: Optional[float] = None
    expected_price_per_kg: Optional[float] = None
    actual_yield_kg: Optional[float] = None
    actual_price_per_kg: Optional[float] = None


class FinancialSummary(BaseModel):
    total_investment: float
    expected_revenue: float
    actual_revenue: float
    expected_profit: float
    actual_profit: float
    suggestion: str


# ─── Buyer Listings ──────────────────────────────────────────────────────
class BuyerListingCreate(BaseModel):
    crop_name: str
    variety: Optional[str] = None
    quantity_kg: float
    max_price_per_kg: Optional[float] = None
    location: Optional[str] = None
    quality_notes: Optional[str] = None


class BuyerListingOut(BaseModel):
    id: int
    buyer_id: int
    buyer_name: str
    buyer_email: str
    buyer_phone: Optional[str]
    crop_name: str
    variety: Optional[str]
    quantity_kg: float
    max_price_per_kg: Optional[float]
    location: Optional[str]
    quality_notes: Optional[str]
    is_active: bool
    created_at: datetime
    class Config: from_attributes = True


# ─── Messages ────────────────────────────────────────────────────────────
class MessageCreate(BaseModel):
    receiver_id: int
    subject: Optional[str] = None
    body: str


class MessageOut(BaseModel):
    id: int
    sender_id: int
    sender_name: str
    receiver_id: int
    receiver_name: str
    subject: Optional[str]
    body: str
    is_read: bool
    created_at: datetime
    class Config: from_attributes = True


# ─── Sensor ─────────────────────────────────────────────────────────────
class SensorReadingCreate(BaseModel):
    farmer_id: int
    sensor_id: str
    moisture_pct: float
    temperature_c: Optional[float] = None


class SensorReadingOut(BaseModel):
    id: int
    sensor_id: str
    moisture_pct: float
    temperature_c: Optional[float]
    recorded_at: datetime
    class Config: from_attributes = True


class AlertOut(BaseModel):
    id: int
    alert_type: str
    message: str
    is_read: bool
    created_at: datetime
    class Config: from_attributes = True
