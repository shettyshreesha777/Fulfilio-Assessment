from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
import models, schemas
from celery_worker import deliver_webhook

router = APIRouter(prefix="/webhooks", tags=["webhooks"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=schemas.WebhookResponse)
def create_webhook(payload: schemas.WebhookCreate, db: Session = Depends(get_db)):
    wh = models.Webhook(url=str(payload.url), event_type=payload.event_type, enabled=payload.enabled)
    db.add(wh)
    db.commit()
    db.refresh(wh)
    return wh

@router.get("/", response_model=list[schemas.WebhookResponse])
def list_webhooks(db: Session = Depends(get_db)):
    return db.query(models.Webhook).all()

@router.put("/{webhook_id}", response_model=schemas.WebhookResponse)
def update_webhook(webhook_id: int, payload: schemas.WebhookCreate, db: Session = Depends(get_db)):
    wh = db.query(models.Webhook).filter(models.Webhook.id == webhook_id).first()
    if not wh:
        raise HTTPException(404, "Webhook not found")
    wh.url = str(payload.url)
    wh.event_type = payload.event_type
    wh.enabled = payload.enabled
    db.add(wh)
    db.commit()
    db.refresh(wh)
    return wh

@router.delete("/{webhook_id}")
def delete_webhook(webhook_id: int, db: Session = Depends(get_db)):
    wh = db.query(models.Webhook).filter(models.Webhook.id == webhook_id).first()
    if not wh:
        raise HTTPException(404, "Webhook not found")
    db.delete(wh)
    db.commit()
    return {"message": "deleted"}

@router.post("/{webhook_id}/test")
def test_webhook(webhook_id: int, db: Session = Depends(get_db)):
    wh = db.query(models.Webhook).filter(models.Webhook.id == webhook_id).first()
    if not wh:
        raise HTTPException(404, "Webhook not found")
    payload = {"event": wh.event_type, "test": True}
    # deliver in background
    deliver_webhook.delay(wh.url, payload)
    return {"message": "Test webhook dispatched"}
