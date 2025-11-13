from sqlalchemy import Column, Integer, String, Boolean, Float, Text
from database import Base

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(128), unique=True, index=True, nullable=False)
    name = Column(String(256), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=True)
    active = Column(Boolean, default=True, nullable=False)

class Webhook(Base):
    __tablename__ = "webhooks"
    id = Column(Integer, primary_key=True, index=True)
    url = Column(String(1024), nullable=False)
    event_type = Column(String(128), nullable=False)  # e.g., product.created, product.deleted
    enabled = Column(Boolean, default=True, nullable=False)

from database import Base

class ProgressTracker:
    def __init__(self, task_id=None):
        self.task_id = task_id
        self.processed = 0
        self.failed = 0

    def update_progress(self, processed, failed):
        self.processed = processed
        self.failed = failed
        print(f"[Task {self.task_id}] Processed={processed}, Failed={failed}")
