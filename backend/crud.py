from sqlalchemy.orm import Session
from sqlalchemy import func
import models, schemas

def upsert_product_by_sku(db: Session, product_in: schemas.ProductCreate):
    # case-insensitive SKU -> use ilike to find existing
    sku_value = product_in.sku.strip()
    existing = db.query(models.Product).filter(func.lower(models.Product.sku) == sku_value.lower()).first()
    if existing:
        existing.sku = sku_value  # normalize
        existing.name = product_in.name
        existing.description = product_in.description
        existing.price = product_in.price
        existing.active = product_in.active
        db.add(existing)
        db.commit()
        db.refresh(existing)
        return existing
    else:
        new = models.Product(
            sku=sku_value,
            name=product_in.name,
            description=product_in.description,
            price=product_in.price,
            active=product_in.active
        )
        db.add(new)
        db.commit()
        db.refresh(new)
        return new

def get_product(db: Session, product_id: int):
    return db.query(models.Product).filter(models.Product.id == product_id).first()

def get_products(db: Session, skip: int = 0, limit: int = 50, filters: dict = None):
    q = db.query(models.Product)
    if not filters:
        filters = {}
    if "sku" in filters and filters["sku"]:
        q = q.filter(models.Product.sku.ilike(f"%{filters['sku']}%"))
    if "name" in filters and filters["name"]:
        q = q.filter(models.Product.name.ilike(f"%{filters['name']}%"))
    if "description" in filters and filters["description"]:
        q = q.filter(models.Product.description.ilike(f"%{filters['description']}%"))
    if "active" in filters and filters["active"] is not None:
        q = q.filter(models.Product.active == filters["active"])
    total = q.count()
    items = q.offset(skip).limit(limit).all()
    return total, items

def update_product(db: Session, product_id: int, patch: schemas.ProductUpdate):
    p = get_product(db, product_id)
    if not p:
        return None
    for field, value in patch.dict(exclude_unset=True).items():
        setattr(p, field, value)
    db.add(p)
    db.commit()
    db.refresh(p)
    return p

def delete_product(db: Session, product_id: int):
    p = get_product(db, product_id)
    if not p:
        return False
    db.delete(p)
    db.commit()
    return True

def delete_all_products(db: Session):
    db.query(models.Product).delete()
    db.commit()
