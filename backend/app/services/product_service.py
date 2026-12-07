
from sqlalchemy.orm import Session

from app.models import Product, Category, Inventory


def search_products(db: Session, search: str = None, category: str = None):

    query = (
        db.query(Product, Category.name, Inventory)
        .join(Category, Product.category_id == Category.id)
        .outerjoin(Inventory, Product.id == Inventory.product_id)
        .filter(Product.is_active == True)
    )

    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))

    if category:
        query = query.filter(Category.name.ilike(f"%{category}%"))

    results = query.all()

    return [
        {
            "name": product.name,
            "price": float(product.price),
            "category": category_name,
            "available_stock": (
                inventory.quantity - inventory.reserved_quantity
                if inventory else None
            )
        }
        for product, category_name, inventory in results
    ]


def get_all_products(db: Session):

    results = (
        db.query(Product, Category.name, Inventory)
        .join(Category, Product.category_id == Category.id)
        .outerjoin(Inventory, Product.id == Inventory.product_id)
        .filter(Product.is_active == True)
        .all()
    )

    return [
        {
            "name": product.name,
            "price": float(product.price),
            "category": category_name,
            "available_stock": (
                inventory.quantity - inventory.reserved_quantity
                if inventory else None
            )
        }
        for product, category_name, inventory in results
    ]
