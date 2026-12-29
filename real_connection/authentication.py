import os
from datetime import datetime, timedelta, timezone
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware # CORSmiddleware Allows the frontend talk to the backend
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext # Used to hash password
from pydantic import BaseModel

app = FastAPI(title="Real-World Auth Demo")

origin = [
    "null",
    "file:///home/phantom/indexs.html", #frontend
    "http://127.0.0.1:8000", #FastAPI
]

# Enable CORS so your frontend (running on a different port) can talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins = origin, # In production, replace "*" with your actual frontend domain and it allows any domain to make request
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"], # Allows post,get,delete,put,patch etc
)

# Load secret from environment variable (fallback provided only for local testing)
SECRET_KEY = os.getenv("SECRET_KEY", "super-secret-production-key-change-me")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Password hashing & OAuth2 scheme setup
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Mock database with a pre-hashed password for "1234"
FAKE_USERS_DB = {
    "admin": {
        "username": "admin",
        "full_name": "System Administrator",
        "hashed_password": pwd_context.hash("1234"),
    }
}


class LoginRequest(BaseModel):
    username: str
    password: str


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials or token expired",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str | None = payload.get("sub")
        if username is None or username not in FAKE_USERS_DB:
            raise credentials_exception
        return FAKE_USERS_DB[username]
    except JWTError:
        raise credentials_exception


@app.post("/login")
def login(credentials: LoginRequest):
    user = FAKE_USERS_DB.get(credentials.username)
    # Verify user exists and password matches the stored hash
    if not user or not pwd_context.verify(credentials.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    access_token = create_access_token(data={"sub": user["username"]})
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/secure")
def read_secure_data(current_user: dict = Depends(get_current_user)):
    return {
        "message": f"Welcome back, {current_user['full_name']}!",
        "secret_data": "Server status: Healthy | Active nodes: 12",
        "username": current_user["username"],
    }
