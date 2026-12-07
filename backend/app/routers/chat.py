
import re

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.knowledge import search_knowledge
from app.llm import generate_response
from app.services.product_service import search_products, get_all_products
from app.services.order_service import get_order_by_number


router = APIRouter(
    prefix="/api/chat",
    tags=["Chatbot"]
)


class ChatRequest(BaseModel):
    question: str


@router.post("/")
def chat(data: ChatRequest, db: Session = Depends(get_db)):

    question = data.question.lower()

    # Check whether the customer provided an order number
    order_match = re.search(
    r"\bord(?=[a-z0-9]*\d)[a-z0-9]+\b",
    question,
    re.IGNORECASE
)
    order = None

    if order_match:
        order = get_order_by_number(db, order_match.group().upper())

        # Do not let the LLM invent details for an unknown order
        if not order:
            return {
                "question": data.question,
                "answer": (
                    f"I couldn't find an order with number "
                    f"{order_match.group().upper()}. "
                    "Please check the order number and try again."
                ),
                "products_found": []
            }

    # Category names and their common synonyms
    categories = {
        "electronics": ["electronics", "electronic"],
        "clothing": ["clothing", "cloth", "clothes", "apparel"],
        "home & kitchen": ["home & kitchen", "home and kitchen"],
        "books": ["books", "book"],
        "accessories": ["accessories", "accessory"]
    }

    # Check whether the customer wants the full catalogue
    catalog_requested = any(word in question for word in [
        "all products", "what products", "show products",
        "list products", "catalog"
    ])

    products = []
    category_requested = False

    # Retrieve product information only if this is not an order query
    if not order and not order_match:

        if catalog_requested:
            products = get_all_products(db)

        else:
            # Check for category requests
            for category, keywords in categories.items():
                if any(keyword in question for keyword in keywords):
                    products = search_products(db, category=category)
                    category_requested = True
                    break

            # If no category was requested, search by product name
            if not category_requested:
                product_keywords = [
                    "laptop", "mouse", "headphones", "smartphone",
                    "shirt", "jeans", "backpack", "bottle",
                    "coffee maker", "clean code"
                ]

                for keyword in product_keywords:
                    if keyword in question:
                        products = search_products(db, search=keyword)
                        break

    # Retrieve knowledge document information
    knowledge = search_knowledge(data.question)
    context = "\n\n".join(knowledge)

    prompt = f"""
    You are a helpful customer support assistant for an online retail store.

    Use the following information to answer the customer.

    Product database information:
    {products}

    Store knowledge:
    {context}

    Customer question:
    {data.question}

    If the information is unavailable, say so.
    Do not invent product prices, stock, order details, or store policies.

    Answer:
    """

    # Generate the answer
    if order:

        answer = (
            f"Your order {order['order_number']} is "
            f"{order['status']}. "
            f"The total amount is ₹{order['total_amount']:.2f}."
        )

        answer += "\n\nItems ordered:"

        for item in order["items"]:
            answer += (
                f"\n- {item['product_name']} x {item['quantity']}"
            )

        if order["payment"]:
            answer += (
                f"\n\nPayment method: {order['payment']['method']}"
                f"\nPayment status: {order['payment']['status']}"
            )

    elif products:

        if catalog_requested or category_requested:
            answer = "Here are the available products:\n"

            for product in products:
                answer += (
                    f"\n- {product['name']} ({product['category']}): "
                    f"₹{product['price']:.2f}, "
                    f"Stock: {product['available_stock']} units"
                )

        else:
            product = products[0]

            answer = (
                f"The {product['name']} costs ₹{product['price']:.2f}. "
                f"There are {product['available_stock']} units currently available."
            )

    else:
        answer = generate_response(prompt)

    return {
        "question": data.question,
        "answer": answer,
        "products_found": products
    }
