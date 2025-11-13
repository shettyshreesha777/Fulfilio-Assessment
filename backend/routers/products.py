from fastapi import APIRouter, Depends, UploadFile, HTTPException, BackgroundTasks, Query
from sqlalchemy.orm import Session
import tempfile, os, uuid
from database import SessionLocal, engine, Base
import models, schemas, crud
from celery_worker import import_csv_task
from utils.progress_tracker import ProgressTracker
from typing import Optional

router = APIRouter(prefix="/products", tags=["products"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

UPLOAD_DIR = "/tmp/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_csv(file: UploadFile, db: Session = Depends(get_db)):
    suffix = os.path.splitext(file.filename)[1]
    task_id = str(uuid.uuid4())
    tmp = tempfile.NamedTemporaryFile(dir="/tmp/uploads", delete=False, suffix=suffix)
    content = await file.read()
    tmp.write(content)
    tmp.flush()
    tmp.close()
    import_csv_task.delay(task_id, tmp.name)
    return {"task_id": task_id}


@router.get("/progress/{task_id}")
def progress(task_id: str):
    tracker = ProgressTracker(task_id)
    return tracker.get()

@router.post("/", response_model=schemas.ProductResponse)
def create_product(payload: schemas.ProductCreate, db: Session = Depends(get_db)):
    p = crud.upsert_product_by_sku(db, payload)
    return p

@router.get("/", response_model=list[schemas.ProductResponse])
def list_products(
    sku: Optional[str] = Query(None),
    name: Optional[str] = Query(None),
    description: Optional[str] = Query(None),
    active: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(25, ge=1, le=200),
    db: Session = Depends(get_db)
):
    skip = (page - 1) * per_page
    filters = {"sku": sku, "name": name, "description": description, "active": active}
    total, items = crud.get_products(db, skip=skip, limit=per_page, filters=filters)
    # we include pagination metadata via headers in response in real app; return simple structure here
    return items

@router.put("/{product_id}", response_model=schemas.ProductResponse)
def update_product(product_id: int, patch: schemas.ProductUpdate, db: Session = Depends(get_db)):
    p = crud.update_product(db, product_id, patch)
    if not p:
        raise HTTPException(status_code=404, detail="Product not found")
    return p

@router.delete("/{product_id}")
def delete_one(product_id: int, db: Session = Depends(get_db)):
    ok = crud.delete_product(db, product_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "deleted"}

@router.delete("/")
def delete_all(db: Session = Depends(get_db)):
    crud.delete_all_products(db)
    return {"message": "All products deleted"}
