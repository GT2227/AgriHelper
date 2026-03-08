"""
AgriHelper  ·  Messaging routes  (Farmer ↔ Buyer)
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.security import get_current_user
from backend.models.user import User
from backend.models.domain import Message
from backend.schemas.schemas import MessageCreate, MessageOut

router = APIRouter()


def _serialize(m: Message) -> MessageOut:
    return MessageOut(
        id=m.id,
        sender_id=m.sender_id,
        sender_name=m.sender.full_name,
        receiver_id=m.receiver_id,
        receiver_name=m.receiver.full_name,
        subject=m.subject,
        body=m.body,
        is_read=m.is_read,
        created_at=m.created_at,
    )


@router.post("/", response_model=MessageOut, status_code=201)
def send_message(
    payload: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    receiver = db.query(User).filter(User.id == payload.receiver_id).first()
    if not receiver:
        raise HTTPException(status_code=404, detail="Recipient not found")
    msg = Message(
        sender_id=current_user.id,
        receiver_id=payload.receiver_id,
        subject=payload.subject,
        body=payload.body,
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return _serialize(msg)


@router.get("/inbox", response_model=List[MessageOut])
def inbox(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    msgs = (
        db.query(Message)
        .filter(Message.receiver_id == current_user.id)
        .order_by(Message.created_at.desc())
        .all()
    )
    return [_serialize(m) for m in msgs]


@router.get("/sent", response_model=List[MessageOut])
def sent(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    msgs = (
        db.query(Message)
        .filter(Message.sender_id == current_user.id)
        .order_by(Message.created_at.desc())
        .all()
    )
    return [_serialize(m) for m in msgs]


@router.patch("/{msg_id}/read")
def mark_read(
    msg_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    msg = db.query(Message).filter(
        Message.id == msg_id,
        Message.receiver_id == current_user.id,
    ).first()
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")
    msg.is_read = True
    db.commit()
    return {"status": "ok"}
