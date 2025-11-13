import os
from celery import Celery
from database import SessionLocal
from utils.csv_parser import process_csv_stream
from utils.progress_tracker import ProgressTracker
import models
import requests
import json

BROKER = os.getenv("CELERY_BROKER_URL", os.getenv("REDIS_URL", "redis://redis:6379/0"))
BACKEND = BROKER

celery = Celery("worker", broker=BROKER, backend=BACKEND)

@celery.task(name="import_csv_task")
def import_csv_task(task_id, file_path):
    from database import SessionLocal
    from utils.csv_parser import process_csv_stream

    db = SessionLocal()
    return process_csv_stream(db, file_path, task_id)

@celery.task
def deliver_webhook(url: str, payload: dict):
    try:
        resp = requests.post(url, json=payload, timeout=10)
        return {"status_code": resp.status_code, "text": resp.text}
    except Exception as e:
        return {"error": str(e)}
