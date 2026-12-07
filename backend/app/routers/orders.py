from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Order, OrderItem, Product, Payment
from pydantic import BaseModel, Field
from fastapi import HTTPException
from app.services.order_service import create_order
from app.models import PaymentMethod
from app.models import Order, OrderItem, Product, Payment, User
router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"]
)
class OrderItemRequest(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class OrderCreateRequest(BaseModel):
    user_id: int
    shipping_address: str
    payment_method: PaymentMethod
    items: list[OrderItemRequest]

@router.get("/")
def get_orders(user_id: int, db: Session = Depends(get_db)):

    # Verify that the user exists
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    orders = (
        db.query(Order)
        .filter(Order.user_id == user_id)
        .order_by(Order.created_at.desc())
        .all()
    )

    return [
        {
            "id": order.id,
            "order_number": order.order_number,
            "status": order.status.value,
            "total_amount": float(order.total_amount),
            "shipping_address": order.shipping_address,
            "created_at": order.created_at
        }
        for order in orders
    ]

@router.get("/{order_id}")
def get_order_details(order_id: int, db: Session = Depends(get_db)):

    order = db.query(Order).filter(Order.id == order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    items = (
        db.query(OrderItem, Product.name)
        .join(Product, OrderItem.product_id == Product.id)
        .filter(OrderItem.order_id == order_id)
        .all()
    )

    payment = (
        db.query(Payment)
        .filter(Payment.order_id == order_id)
        .first()
    )

    return {
        "id": order.id,
        "order_number": order.order_number,
        "status": order.status.value,
        "total_amount": order.total_amount,
        "shipping_address": order.shipping_address,
        "created_at": order.created_at,
        "items": [
            {
                "product_name": product_name,
                "quantity": item.quantity,
                "unit_price": item.unit_price
            }
            for item, product_name in items
        ],
        "payment": {
            "method": payment.method.value,
            "status": payment.status.value,
            "amount": payment.amount,
            "transaction_reference": payment.transaction_reference
        } if payment else None
    }

@router.post("/")
def create_new_order(data: OrderCreateRequest, db: Session = Depends(get_db)):

    try:
        order = create_order(
            db=db,
            user_id=data.user_id,
            shipping_address=data.shipping_address,
            items=[
                item.model_dump()
                for item in data.items
            ],
            payment_method=data.payment_method
        )

        return {
            "message": "Order created successfully",
            "order": order
        }

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )