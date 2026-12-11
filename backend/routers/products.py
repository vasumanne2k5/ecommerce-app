from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db

router = APIRouter(prefix="/products", tags=["Products"])


# C = Create: add a toy
@router.post("", response_model=schemas.ProductOut, status_code=201)
def create_product(data: schemas.ProductCreate, db: Session = Depends(get_db)):
    product = models.Product(**data.model_dump())
    db.add(product)       # put the card in the drawer
    db.commit()           # save it for real
    db.refresh(product)   # re-read it so we get the new id
    return product


# R = Read: list and search toys
@router.get("", response_model=list[schemas.ProductOut])
def list_products(
    search: str | None = None,
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = select(models.Product)

    if search:
        like = f"%{search}%"
        query = query.where(
            or_(models.Product.name.ilike(like), models.Product.description.ilike(like))
        )
    if min_price is not None:
        query = query.where(models.Product.price >= min_price)
    if max_price is not None:
        query = query.where(models.Product.price <= max_price)

    query = query.order_by(models.Product.id).offset(skip).limit(limit)
    return db.scalars(query).all()


# R = Read: one toy
@router.get("/{product_id}", response_model=schemas.ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(models.Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Toy not found")
    return product


# U = Update: change a toy
@router.patch("/{product_id}", response_model=schemas.ProductOut)
def update_product(product_id: int, data: schemas.ProductUpdate, db: Session = Depends(get_db)):
    product = db.get(models.Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Toy not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)    # only change what was sent

    db.commit()
    db.refresh(product)
    return product


# D = Delete: remove a toy
@router.delete("/{product_id}", status_code=204)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(models.Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Toy not found")
    db.delete(product)
    db.commit()