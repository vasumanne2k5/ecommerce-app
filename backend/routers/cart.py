from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from dependencies import get_current_user

router = APIRouter(prefix="/cart", tags=["Cart"])


def build_cart(user: models.User, db: Session) -> schemas.CartOut:
    """Look inside the basket and add up the price."""
    items = db.scalars(
        select(models.CartItem)
        .where(models.CartItem.user_id == user.id)
        .order_by(models.CartItem.id)
    ).all()
    total = sum(float(i.product.price) * i.quantity for i in items)
    return schemas.CartOut(
        items=[schemas.CartItemOut.model_validate(i) for i in items],
        total=round(total, 2),
    )


def get_my_item(item_id: int, user: models.User, db: Session) -> models.CartItem:
    """Find an item, but only if it's in MY basket."""
    item = db.get(models.CartItem, item_id)
    if item is None or item.user_id != user.id:
        raise HTTPException(status_code=404, detail="Item not found in your cart")
    return item


# Look in my basket
@router.get("", response_model=schemas.CartOut)
def view_cart(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    return build_cart(user, db)


# Put a toy in my basket
@router.post("/items", response_model=schemas.CartOut)
def add_to_cart(
    data: schemas.CartItemAdd,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    product = db.get(models.Product, data.product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Toy not found")

    item = db.scalar(
        select(models.CartItem).where(
            models.CartItem.user_id == user.id,
            models.CartItem.product_id == data.product_id,
        )
    )
    new_quantity = (item.quantity if item else 0) + data.quantity
    if new_quantity > product.stock:
        raise HTTPException(status_code=400, detail=f"Only {product.stock} in stock")

    if item:
        item.quantity = new_quantity
    else:
        db.add(models.CartItem(user_id=user.id, product_id=data.product_id, quantity=data.quantity))
    db.commit()
    return build_cart(user, db)


# Change how many of a toy are in my basket
@router.patch("/items/{item_id}", response_model=schemas.CartOut)
def update_cart_item(
    item_id: int,
    data: schemas.CartItemUpdate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    item = get_my_item(item_id, user, db)
    if data.quantity > item.product.stock:
        raise HTTPException(status_code=400, detail=f"Only {item.product.stock} in stock")
    item.quantity = data.quantity
    db.commit()
    return build_cart(user, db)


# Take a toy out of my basket
@router.delete("/items/{item_id}", response_model=schemas.CartOut)
def remove_cart_item(
    item_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    item = get_my_item(item_id, user, db)
    db.delete(item)
    db.commit()
    return build_cart(user, db)