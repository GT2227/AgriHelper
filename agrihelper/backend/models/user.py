"""
AgriHelper  ·  User ORM model
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, SmallInteger
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.core.database import Base


class Role(Base):
    __tablename__ = "roles"

    id = Column(SmallInteger, primary_key=True, autoincrement=True)
    name = Column(String(30), nullable=False, unique=True)
    created_at = Column(DateTime, server_default=func.now())

    users = relationship("User", back_populates="role")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(180), nullable=False, unique=True)
    hashed_password = Column(String(255), nullable=False)
    role_id = Column(SmallInteger, ForeignKey("roles.id"), nullable=False)
    phone = Column(String(20))
    location = Column(String(120))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    role = relationship("Role", back_populates="users")
    farmer_profile = relationship("FarmerProfile", back_populates="user", uselist=False)
    expenses = relationship("Expense", back_populates="farmer")
    expected_return = relationship("ExpectedReturn", back_populates="farmer", uselist=False)
    buyer_listings = relationship("BuyerListing", back_populates="buyer")
    sensor_readings = relationship("SensorReading", back_populates="farmer")
    alerts = relationship("Alert", back_populates="farmer")
    sent_messages = relationship("Message", foreign_keys="Message.sender_id", back_populates="sender")
    received_messages = relationship("Message", foreign_keys="Message.receiver_id", back_populates="receiver")
