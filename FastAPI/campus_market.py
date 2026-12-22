from typing import Optional
from fastapi import FastAPI, Path, Query
from pydantic import BaseModel, Field

app = FastAPI(title="Molyko Campus MarketPlace API")

# ==========================================
# 1. NESTED PYDANTIC MODELS
# ==========================================
class Seller(BaseModel):
    name: str = Field(
        ...,
        min_length=2,
        max_length=20,
        pattern="^[a-zA-Z]+(?: [a-zA-Z]+)*$",
        description="Name should only contain letters and single spaces.",
    )
    quarter: str = Field(..., min_length=2, max_length=30)
    phone: int = Field(..., gt=0)


class Product(BaseModel):
    title: str = Field(
        ...,
        min_length=2,
        max_length=30,
        pattern="^[a-zA-Z0-9 ]+$",
        description="Title should only contain letters, numbers, and spaces.",
    )
    price: float = Field(..., gt=0)  # Removed 'pattern' because price is a float
    condition: str = Field(..., min_length=2, max_length=20)
    seller: Seller


# Temporary list in memory (we will replace this with PostgreSQL tomorrow)
items_db: list[dict] = []


# ==========================================
# 2. POST ROUTE (Create & Save Product)
# ==========================================
@app.post("/products")
def create_product(item: Product):
    product_data = item.model_dump()
    product_data["id"] = len(items_db) + 1
    items_db.append(product_data)
    return product_data


# ==========================================
# 3. GET ROUTES (Read & Filter Products)
# ==========================================
@app.get("/products")
def get_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=50),
    max_price: Optional[float] = Query(None, gt=0),
):
    results = items_db

    if max_price is not None:
        results = [item for item in results if item["price"] <= max_price]

    return results[skip : skip + limit]


@app.get("/products/{product_id}")
def get_single_product(product_id: int = Path(..., ge=1)):
    for item in items_db:
        if item["id"] == product_id:
            return item
    return {"error": "Product not found"}


@app.get("/sellers/search")
def search_seller(
    name: str = Query(
        ...,
        min_length=2,
        max_length=20,
        pattern="^[a-zA-Z]+(?: [a-zA-Z]+)*$",
    )
):
    return [
        item for item in items_db if item["seller"]["name"].lower() == name.lower()
    ]
