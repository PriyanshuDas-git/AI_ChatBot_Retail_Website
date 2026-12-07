
from sqlalchemy.orm import Session

from app.models import Order, OrderItem, Product, Payment

from uuid import uuid4

from app.models import (
    User,
    Inventory,
    OrderStatus,
    PaymentMethod,
    PaymentStatus
)


def get_order_by_number(db: Session, order_number: str):

    order = (
        db.query(Order)
        .filter(Order.order_number == order_number.upper())
        .first()
    )

    if not order:
        return None

    items = (
        db.query(OrderItem, Product.name)
        .join(Product, OrderItem.product_id == Product.id)
        .filter(OrderItem.order_id == order.id)
        .all()
    )

    payment = (
        db.query(Payment)
        .filter(Payment.order_id == order.id)
        .first()
    )

    return {
        "order_number": order.order_number,
        "status": order.status.value,
        "total_amount": float(order.total_amount),
        "created_at": order.created_at,
        "items": [
            {
                "product_name": product_name,
                "quantity": item.quantity,
                "unit_price": float(item.unit_price)
            }
            for item, product_name in items
        ],
        "payment": {
            "method": payment.method.value,
            "status": payment.status.value,
            "amount": float(payment.amount)
        } if payment else None
    }


def create_order(
    db: Session,
    user_id: int,
    shipping_address: str,
    items: list,
    payment_method: PaymentMethod
):
    try:
        # Verify that the customer exists
        user = db.query(User).filter(User.id == user_id).first()

        if not user:
            raise ValueError("Customer not found")

        if not items:
            raise ValueError("Order must contain at least one product")

        # Prevent duplicate product entries
        product_ids = [item["product_id"] for item in items]

        if len(product_ids) != len(set(product_ids)):
            raise ValueError("Duplicate products are not allowed")

        order_items = []
        total_amount = 0

        # Validate products and reserve inventory
        for item in items:

            product = (
                db.query(Product)
                .filter(
                    Product.id == item["product_id"],
                    Product.is_active == True
                )
                .first()
            )

            if not product:
                raise ValueError(
                    f"Product {item['product_id']} not found"
                )

            quantity = item["quantity"]

            if quantity <= 0:
                raise ValueError("Quantity must be greater than zero")

            inventory = (
                db.query(Inventory)
                .filter(Inventory.product_id == product.id)
                .with_for_update()
                .first()
            )

            if not inventory:
                raise ValueError(
                    f"Inventory not found for {product.name}"
                )

            available_stock = (
                inventory.quantity - inventory.reserved_quantity
            )

            if quantity > available_stock:
                raise ValueError(
                    f"Only {available_stock} units of "
                    f"{product.name} are available"
                )

            # Reserve the requested quantity
            inventory.reserved_quantity += quantity

            unit_price = float(product.price)
            total_amount += unit_price * quantity

            order_items.append({
                "product_id": product.id,
                "quantity": quantity,
                "unit_price": unit_price
            })

        # Create the order
        order = Order(
            order_number=f"ORD{uuid4().hex[:12].upper()}",
            user_id=user_id,
            status=OrderStatus.PENDING,
            total_amount=total_amount,
            shipping_address=shipping_address
        )

        db.add(order)
        db.flush()

        # Create order items
        for item in order_items:
            db.add(
                OrderItem(
                    order_id=order.id,
                    product_id=item["product_id"],
                    quantity=item["quantity"],
                    unit_price=item["unit_price"]
                )
            )

        # Create a pending payment record
        payment = Payment(
            order_id=order.id,
            amount=total_amount,
            method=payment_method,
            status=PaymentStatus.PENDING
        )

        db.add(payment)

        db.commit()

        return {
            "order_number": order.order_number,
            "status": order.status.value,
            "total_amount": float(order.total_amount),
            "shipping_address": order.shipping_address
        }

    except Exception:
        db.rollback()
        raise
