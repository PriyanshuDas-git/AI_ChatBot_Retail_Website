
from fastapi import FastAPI, HTTPException
from app.routers import products
from app.routers import categories
from app.routers import orders
from app.routers import auth
from app.routers import supports,chat
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine

app = FastAPI(
    title="RetailAssist API",
    description="Backend for RetailAssist AI",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to RetailAssist API"
    }


@app.get("/health/db")
def check_database():

    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))

            return {
                "database": "connected",
                "result": result.scalar()
            }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )


app.include_router(products.router)
app.include_router(categories.router)
app.include_router(orders.router)
app.include_router(auth.router)
app.include_router(supports.router)
app.include_router(chat.router)