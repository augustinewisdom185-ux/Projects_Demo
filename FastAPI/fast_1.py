import time
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI(title="Learning FastAPI")


# ==========================================
# 1. Pydantic Models (Request & Response)
# ==========================================
class User(BaseModel):  # Internal/Backend schema
    name: str
    age: int
    password: str


class UserResponse(BaseModel):  # Safe response schema (hides password)
    name: str
    age: int


# ==========================================
# 2. Custom Exceptions & Handlers
# ==========================================
class UserNotFoundException(Exception):
    def __init__(self, number: int):
        self.number = number


@app.exception_handler(UserNotFoundException)
def user_not_found_handler(request: Request, exc: UserNotFoundException):
    return JSONResponse(
        status_code=404,
        content={
            "Status": "Error",
            "Message": f"Number {exc.number} Not found",
        },
    )


# ==========================================
# 3. Dependencies (Reusable Logic & Auth)
# ==========================================
def common_logic():
    return {"Message": "Common logic executed"}


def get_current_user():
    return {"User": "Ojong"}


def verify_token(token: str = Header(None)):
    if token != "mytoken":
        raise HTTPException(
            status_code=401,
            detail="Unauthorized Access",
        )
    return {"User": "Authorized User"}


# ==========================================
# 4. HTTP Middleware (Logging & Timing)
# ==========================================
@app.middleware("http")
async def my_middleware(request: Request, call_next):
    print("Request Received")
    response = await call_next(request)
    print("Response Sent")
    return response


@app.middleware("http")
async def log_middleware(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    processed_time = time.time() - start_time

    print(f"Path: {request.url.path} | Time: {processed_time:.4f}s")
    return response


# ==========================================
# 5. API Endpoints
# ==========================================

# --- Users & Response Filtering ---
@app.get("/user", response_model=UserResponse)
def get_user():
    return {
        "name": "Ebe",
        "age": 23,
        "password": "123456",  # Automatically stripped by UserResponse
    }


@app.post("/create_user", status_code=status.HTTP_201_CREATED)
def create_user():
    return {"Message": "User Created."}


@app.get("/users")
def get_users():
    return {
        "Status": "Success",
        "Message": "User Fetched",
        "Data": {
            "Name": "Ebe",
            "Age": 20,
        },
    }


# --- Path Parameters & Error Handling ---
@app.get("/products/{item_id}")
def get_products(item_id: int):
    if item_id != 1:
        raise HTTPException(status_code=404, detail="Product Not Found")
    return {"id": 1, "Name": "Augustine"}


@app.get("/user/{number}")
def get_number(number: int):
    if number in range(0, 101):
        return {
            "Message": "Number is in right range",
            "Number": number,
        }
    raise UserNotFoundException(number)


# --- Dependency Injection & Header Auth ---
@app.get("/about")
def about(data=Depends(common_logic)):
    return data


@app.get("/profile")
def profile(user=Depends(get_current_user)):
    return user


@app.get("/dashboard")
def dashboard(user=Depends(get_current_user)):
    return user


@app.get("/secure-data")
def secure_data(user=Depends(verify_token)):
    return {
        "Message": "Secure data accessed",
        "User": user,
    }
