"""
AgriHelper  ·  All domain ORM models
"""
from sqlalchemy import (
    Column, Integer, BigInteger, SmallInteger, String, Text, Boolean,
    DateTime, Date, Numeric, Enum, ForeignKey
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.core.database import Base


# ── Crop Knowledge ──────────────────────────────────────────────────────
class Crop(Base):
    __tablename__ = "crops"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    growth_timeline = Column(String(120))
    image_url = Column(String(255))
    created_at = Column(DateTime, server_default=func.now())

    varieties = relationship("CropVariety", back_populates="crop", cascade="all,delete")
    soil_types = relationship("CropSoilType", back_populates="crop", cascade="all,delete")
    inputs = relationship("CropInput", back_populates="crop", cascade="all,delete")
    modules = relationship("CropModule", back_populates="crop", cascade="all,delete", order_by="CropModule.chapter_no")


class CropVariety(Base):
    __tablename__ = "crop_varieties"

    id = Column(Integer, primary_key=True, autoincrement=True)
    crop_id = Column(Integer, ForeignKey("crops.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)

    crop = relationship("Crop", back_populates="varieties")


class CropSoilType(Base):
    __tablename__ = "crop_soil_types"

    id = Column(Integer, primary_key=True, autoincrement=True)
    crop_id = Column(Integer, ForeignKey("crops.id", ondelete="CASCADE"), nullable=False)
    soil_type = Column(String(80), nullable=False)
    notes = Column(Text)

    crop = relationship("Crop", back_populates="soil_types")


class CropInput(Base):
    __tablename__ = "crop_inputs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    crop_id = Column(Integer, ForeignKey("crops.id", ondelete="CASCADE"), nullable=False)
    input_type = Column(
        Enum("manure", "fertilizer", "bio_pesticide", "organic_pest_control"),
        nullable=False
    )
    name = Column(String(120), nullable=False)
    dosage = Column(String(120))
    notes = Column(Text)

    crop = relationship("Crop", back_populates="inputs")


class CropModule(Base):
    __tablename__ = "crop_modules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    crop_id = Column(Integer, ForeignKey("crops.id", ondelete="CASCADE"), nullable=False)
    chapter_no = Column(SmallInteger, nullable=False)
    title = Column(String(180), nullable=False)
    content = Column(Text, nullable=False)

    crop = relationship("Crop", back_populates="modules")


# ── Farmer Profile ──────────────────────────────────────────────────────
class FarmerProfile(Base):
    __tablename__ = "farmer_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    crop_name = Column(String(100), nullable=False)
    crop_variety = Column(String(100))
    land_area_acres = Column(Numeric(8, 2))
    sowing_date = Column(Date)
    expected_harvest_date = Column(Date)
    notes = Column(Text)

    user = relationship("User", back_populates="farmer_profile")


# ── Expenses ────────────────────────────────────────────────────────────
class ExpenseCategory(Base):
    __tablename__ = "expense_categories"

    id = Column(SmallInteger, primary_key=True, autoincrement=True)
    name = Column(String(60), nullable=False, unique=True)

    expenses = relationship("Expense", back_populates="category")


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    farmer_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    category_id = Column(SmallInteger, ForeignKey("expense_categories.id"), nullable=False)
    item_name = Column(String(180), nullable=False)
    quantity = Column(Numeric(10, 2))
    unit = Column(String(30))
    unit_price = Column(Numeric(10, 2), nullable=False)
    purchase_date = Column(Date, nullable=False)
    notes = Column(Text)
    created_at = Column(DateTime, server_default=func.now())

    farmer = relationship("User", back_populates="expenses")
    category = relationship("ExpenseCategory", back_populates="expenses")

    @property
    def total_amount(self):
        if self.quantity and self.unit_price:
            return float(self.quantity) * float(self.unit_price)
        return float(self.unit_price)


class ExpectedReturn(Base):
    __tablename__ = "expected_returns"

    id = Column(Integer, primary_key=True, autoincrement=True)
    farmer_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    expected_yield_kg = Column(Numeric(10, 2))
    expected_price_per_kg = Column(Numeric(8, 2))
    actual_yield_kg = Column(Numeric(10, 2))
    actual_price_per_kg = Column(Numeric(8, 2))
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    farmer = relationship("User", back_populates="expected_return")


# ── Buyer Listings ──────────────────────────────────────────────────────
class BuyerListing(Base):
    __tablename__ = "buyer_listings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    buyer_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    crop_name = Column(String(100), nullable=False)
    variety = Column(String(100))
    quantity_kg = Column(Numeric(10, 2), nullable=False)
    max_price_per_kg = Column(Numeric(8, 2))
    location = Column(String(120))
    quality_notes = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    buyer = relationship("User", back_populates="buyer_listings")


# ── Messages ────────────────────────────────────────────────────────────
class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sender_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    receiver_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    subject = Column(String(200))
    body = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())

    sender = relationship("User", foreign_keys=[sender_id], back_populates="sent_messages")
    receiver = relationship("User", foreign_keys=[receiver_id], back_populates="received_messages")


# ── Sensor Readings ─────────────────────────────────────────────────────
class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    farmer_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    sensor_id = Column(String(80), nullable=False)
    moisture_pct = Column(Numeric(5, 2), nullable=False)
    temperature_c = Column(Numeric(5, 2))
    recorded_at = Column(DateTime, server_default=func.now())

    farmer = relationship("User", back_populates="sensor_readings")


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    farmer_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    alert_type = Column(Enum("low_moisture", "high_moisture", "info"), nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())

    farmer = relationship("User", back_populates="alerts")
