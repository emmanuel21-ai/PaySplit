import json

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.webhook_event import WebhookEvent
from app.integrations.payscribe_webhooks import (
    verify_payscribe_webhook,
    PayscribeWebhookError,
)

router = APIRouter(
    prefix="/webhooks/payscribe",
    tags=["Payscribe Webhooks"],
)


@router.post("/")
async def receive_payscribe_webhook(
    request: Request,
    db: Session = Depends(get_db),
    event_id: str = Header(default="", alias="X-Payscribe-Event-Id"),
    timestamp: str = Header(default="", alias="X-Payscribe-Timestamp"),
    signature: str = Header(default="", alias="X-Payscribe-Signature"),
    event_type: str = Header(default="", alias="X-Payscribe-Event"),
):
    raw_body = await request.body()

    try:
        verify_payscribe_webhook(
            raw_body=raw_body,
            event_id=event_id,
            timestamp=timestamp,
            signature=signature,
        )
    except PayscribeWebhookError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc

    try:
        payload = json.loads(raw_body)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise HTTPException(
            status_code=400,
            detail="Invalid webhook JSON.",
        ) from exc

    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Invalid webhook payload.")

    existing = db.query(WebhookEvent).filter(
        WebhookEvent.event_id == event_id
    ).first()

    if existing:
        return {
            "status": "duplicate",
            "event_id": event_id,
            "processed": False,
        }

    event = WebhookEvent(
        provider="payscribe",
        event_id=event_id,
        event_type=event_type or payload.get("event_type") or payload.get("event", "unknown"),
        status="received",
    )

    db.add(event)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return {
            "status": "duplicate",
            "event_id": event_id,
            "processed": False,
        }
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save webhook event.",
        )

    return {
        "status": "accepted",
        "event_id": event_id,
        "event_type": event.event_type,
        "processed": False,
    }
