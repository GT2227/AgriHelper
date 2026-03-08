"""
AgriHelper  ·  Sensor routes  (Premium Farmer)
  POST /api/sensor/reading  — ingest reading from hardware sensor
  GET  /api/sensor/readings — latest N readings for the current farmer
  GET  /api/sensor/alerts   — unread alerts for the current farmer
  PATCH /api/sensor/alerts/{id}/read — mark alert read
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.security import require_role
from backend.core.config import settings
from backend.models.user import User
from backend.models.domain import SensorReading, Alert
from backend.schemas.schemas import SensorReadingCreate, SensorReadingOut, AlertOut

router = APIRouter()
_premium = require_role("premium_farmer")


def _check_and_create_alert(db: Session, farmer_id: int, moisture: float, sensor_id: str):
    """Server-side threshold check — creates an alert if thresholds are breached."""
    if moisture < settings.MOISTURE_LOW_THRESHOLD:
        alert = Alert(
            farmer_id=farmer_id,
            alert_type="low_moisture",
            message=(
                f"⚠️ Low soil moisture detected on sensor '{sensor_id}': "
                f"{moisture:.1f}% (threshold: {settings.MOISTURE_LOW_THRESHOLD}%). "
                "Consider irrigation soon."
            ),
        )
        db.add(alert)

    elif moisture > settings.MOISTURE_HIGH_THRESHOLD:
        alert = Alert(
            farmer_id=farmer_id,
            alert_type="high_moisture",
            message=(
                f"⚠️ High soil moisture detected on sensor '{sensor_id}': "
                f"{moisture:.1f}% (threshold: {settings.MOISTURE_HIGH_THRESHOLD}%). "
                "Check drainage and reduce irrigation."
            ),
        )
        db.add(alert)


@router.post("/reading", response_model=SensorReadingOut, status_code=201)
def ingest_reading(
    payload: SensorReadingCreate,
    db: Session = Depends(get_db),
):
    """
    Hardware sensor endpoint — no user auth required (sensor uses farmer_id + sensor_id).
    In production, secure with an API key header.
    """
    # Validate farmer exists and is premium
    from backend.models.user import User as UserModel
    farmer = db.query(UserModel).filter(UserModel.id == payload.farmer_id).first()
    if not farmer or farmer.role.name != "premium_farmer":
        raise HTTPException(status_code=403, detail="farmer_id must belong to a premium_farmer")

    reading = SensorReading(
        farmer_id=payload.farmer_id,
        sensor_id=payload.sensor_id,
        moisture_pct=payload.moisture_pct,
        temperature_c=payload.temperature_c,
    )
    db.add(reading)

    # Threshold-based alert logic runs server-side immediately after ingestion
    _check_and_create_alert(db, payload.farmer_id, payload.moisture_pct, payload.sensor_id)

    db.commit()
    db.refresh(reading)
    return reading


@router.get("/readings", response_model=List[SensorReadingOut])
def get_readings(
    limit: int = Query(default=50, le=500),
    sensor_id: Optional[str] = None,
    current_user: User = Depends(_premium),
    db: Session = Depends(get_db),
):
    """Return the latest sensor readings for the authenticated premium farmer."""
    q = db.query(SensorReading).filter(SensorReading.farmer_id == current_user.id)
    if sensor_id:
        q = q.filter(SensorReading.sensor_id == sensor_id)
    return q.order_by(SensorReading.recorded_at.desc()).limit(limit).all()


@router.get("/alerts", response_model=List[AlertOut])
def get_alerts(
    unread_only: bool = False,
    current_user: User = Depends(_premium),
    db: Session = Depends(get_db),
):
    q = db.query(Alert).filter(Alert.farmer_id == current_user.id)
    if unread_only:
        q = q.filter(Alert.is_read == False)
    return q.order_by(Alert.created_at.desc()).all()


@router.patch("/alerts/{alert_id}/read")
def mark_alert_read(
    alert_id: int,
    current_user: User = Depends(_premium),
    db: Session = Depends(get_db),
):
    alert = db.query(Alert).filter(
        Alert.id == alert_id,
        Alert.farmer_id == current_user.id,
    ).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.is_read = True
    db.commit()
    return {"status": "ok"}
