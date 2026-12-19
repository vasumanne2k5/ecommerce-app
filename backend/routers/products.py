from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from dependencies import get_current_admin

router = APIRouter(prefix="/products", tags=["Products"])


# 🔒 Create: admin only
@router.post("", response_model=schemas.ProductOut, status_code=201)
def create_product(
    data: schemas.ProductCreate,
    db: Session = Depends(get_db),
    admin: models.User = Depends(get_current_admin),
):
    product = models.Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


# 🔓 List, search, filter and sort
@router.get("", response_model=list[schemas.ProductOut])
def list_products(
    search: str | None = None,
    category: str | None = None,
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    sort: str = Query(default="newest", pattern="^(newest|price_asc|price_desc|name)$"),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = select(models.Product)

    if search:
        like = f"%{search}%"
        query = query.where(
            or_(
                models.Product.name.ilike(like),
                models.Product.description.ilike(like),
                models.Product.brand.ilike(like),
                models.Product.category.ilike(like),
            )
        )
    if category:
        query = query.where(models.Product.category == category)
    if min_price is not None:
        query = query.where(models.Product.price >= min_price)
    if max_price is not None:
        query = query.where(models.Product.price <= max_price)

    sort_options = {
        "newest": models.Product.id.desc(),
        "price_asc": models.Product.price.asc(),
        "price_desc": models.Product.price.desc(),
        "name": models.Product.name.asc(),
    }
    # the second sort (id) keeps the order steady when two products tie
    query = query.order_by(sort_options[sort], models.Product.id).offset(skip).limit(limit)
    return db.scalars(query).all()


# 🔓 The aisles and how many products are in each (must be ABOVE /{product_id})
@router.get("/categories", response_model=list[schemas.CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    rows = db.execute(
        select(models.Product.category, func.count(models.Product.id))
        .group_by(models.Product.category)
        .order_by(models.Product.category)
    ).all()
    return [{"name": name, "count": count} for name, count in rows]


# 🔓 One product
@router.get("/{product_id}", response_model=schemas.ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(models.Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


# 🔒 Update: admin only
@router.patch("/{product_id}", response_model=schemas.ProductOut)
def update_product(
    product_id: int,
    data: schemas.ProductUpdate,
    db: Session = Depends(get_db),
    admin: models.User = Depends(get_current_admin),
):
    product = db.get(models.Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)
    return product


# 🔒 Delete: admin only
@router.delete("/{product_id}", status_code=204)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    admin: models.User = Depends(get_current_admin),
):
    product = db.get(models.Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    db.commit()