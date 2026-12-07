
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Product, Category, Inventory

router = APIRouter(
    prefix="/api/products",
    tags=["Products"]
)



@router.get("/")
def get_products(
    category_id: int | None = None,
    search: str | None = None,
    db: Session = Depends(get_db)
):
    query = (
        db.query(Product, Category, Inventory)
        .join(Category, Product.category_id == Category.id)
        .outerjoin(Inventory, Product.id == Inventory.product_id)
        .filter(Product.is_active.is_(True))
    )
    if search and search.strip():
        query = query.filter(
            Product.name.ilike(f"%{search.strip()}%")
        )
    if category_id is not None:
        query = query.filter(Product.category_id == category_id)
    
    products = query.all()

    return [
        {
            "id": product.id,
            "name": product.name,
            "sku": product.sku,
            "description": product.description,
            "price": product.price,
            "category": category.name,
            "available_stock": (
                inventory.quantity - inventory.reserved_quantity
                if inventory else None
            )
        }
        for product, category, inventory in products
    ]




@router.get("/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    result = (
        db.query(Product, Category, Inventory)
        .join(Category, Product.category_id == Category.id)
        .outerjoin(Inventory, Product.id == Inventory.product_id)
        .filter(
            Product.id == product_id,
            Product.is_active.is_(True)
        )
        .first()
    )

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    product, category, inventory = result

    return {
        "id": product.id,
        "name": product.name,
        "sku": product.sku,
        "description": product.description,
        "price": product.price,
        "category": category.name,
        "available_stock": (
            inventory.quantity - inventory.reserved_quantity
            if inventory else None
        )
    }
