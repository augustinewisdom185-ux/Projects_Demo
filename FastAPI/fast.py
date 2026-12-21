from typing import Optional
from fastapi import FastAPI, Path, Query
from pydantic import BaseModel

# ==========================================
# APP INITIALIZATION & NOTES
# ==========================================
app = FastAPI(title="home")

"""
GET: 
PUT:
UPDATE:
DELETE:

gt: greater than
lt: less than
le: less than equal to 
"""

# ==========================================
# PYDANTIC MODELS
# ==========================================
class Address(BaseModel):
    city: str
    pincode: int

class User(BaseModel):
    name: str
    age: int
    address: Address

# ==========================================
# GET ROUTES
# ==========================================

# Home
@app.get("/")
async def home():
    return {"name": "Hello FastApi"}

# About route
@app.get("/about")
def about():
    return {"message": "THhs is the about page"}

# User route and it returns only one user at a time
@app.get("/users/{user_id}")
def get_users(user_id: int):
    # int is to validate the user and it must be integer you can also change to string(str)
    return {"user_id": user_id}

@app.get("/users")
def user(
    name: Optional[str] = Query(
        ...,
        min_length=2,
        max_length=20,
        pattern="^[a-zA-Z]+(?: [a-zA-Z]+)*$",
        description="Name must contain only letters and spaces",
    )  # This is the validation rule
):
    return {"Name": name}


@app.get("/items")
def product(name: str = None, price: float = 0.0):
    return {
        "Name of item": name,
        "Price": price,
    }


# ==========================================
# POST ROUTES
# ==========================================
@app.post("/create-user")
def created_user(user: User):
    return user

# ARCHIVED / REFERENCE NOTES

"""
# Posting(JSON file) sending into our backend
class Users(BaseModel):
    name: str
    age: int
    email: str

@app.post("/create-user") # called root, /==Path
def create_user(user: Users):
    return {
        "Message": "User Created",
        "Data": user
    }
"""
