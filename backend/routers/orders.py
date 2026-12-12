from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from dependencies import get_current_user

router = APIRouter(prefix="/orders", tags=["Orders"])


def get_order_or_404(order_id: int, user: models.User, db: Session) -> models.Order:
    """Owners can see their own orders. Admins can see all."""
    order = db.get(models.Order, order_id)
    if order is None or (order.user_id != user.id and not user.is_admin):
        raise HTTPException(status_code=404, detail="Order not found")
    return order


# Walk to the counter with the basket
@router.post("/checkout", response_model=schemas.OrderOut, status_code=201)
def checkout(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    cart_items = db.scalars(
        select(models.CartItem).where(models.CartItem.user_id == user.id)
    ).all()
    if not cart_items:
        raise HTTPException(status_code=400, detail="Your cart is empty")

    order = models.Order(user_id=user.id, status="pending", total=0)
    db.add(order)

    total = 0.0
    for cart_item in cart_items:
        # sticky note on the shelf: nobody else can change this toy until we finish
        product = db.scalar(
            select(models.Product)
            .where(models.Product.id == cart_item.product_id)
            .with_for_update()
        )
        if product.stock < cart_item.quantity:
            name = product.name
            db.rollback()  # undo everything, as if nothing happened
            raise HTTPException(status_code=400, detail=f"Sorry, not enough stock for {name}")

        product.stock -= cart_item.quantity   # take toys off the shelf
        order.items.append(
            models.OrderItem(
                product_id=product.id,
                quantity=cart_item.quantity,
                price_at_purchase=product.price,   # remember today's price
            )
        )
        total += float(product.price) * cart_item.quantity
        db.delete(cart_item)                  # empty the basket

    order.total = round(total, 2)
    db.commit()     # save everything at once, or nothing at all
    db.refresh(order)
    return order


# My receipts
@router.get("", response_model=list[schemas.OrderOut])
def my_orders(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    query = (
        select(models.Order)
        .where(models.Order.user_id == user.id)
        .order_by(models.Order.id.desc())   # newest first
    )
    return db.scalars(query).all()


# One receipt
@router.get("/{order_id}", response_model=schemas.OrderOut)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    return get_order_or_404(order_id, user, db)


# Change my mind (only before paying)
@router.post("/{order_id}/cancel", response_model=schemas.OrderOut)
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    order = get_order_or_404(order_id, user, db)
    if order.status != "pending":
        raise HTTPException(status_code=400, detail="Only pending orders can be cancelled")

    for item in order.items:
        product = db.get(models.Product, item.product_id)
        product.stock += item.quantity     # put toys back on the shelf
    order.status = "cancelled"
    db.commit()
    db.refresh(order)
    return order