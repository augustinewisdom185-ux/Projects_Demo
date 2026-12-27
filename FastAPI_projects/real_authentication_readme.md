# Real-World Auth Demo (FastAPI + JWT)

A lightweight, runnable authentication API built with **FastAPI**, **OAuth2**, **JSON Web Tokens (JWT)**, and **bcrypt** password hashing. It demonstrates how to securely authenticate users, issue time-limited access tokens, and protect private API endpoints.

---

## Features

* **Secure Password Hashing:** Uses `passlib` with `bcrypt` (automatically salted and slow to compute, protecting against brute-force and rainbow table attacks).
* **JWT Authentication:** Issues `HS256`-signed bearer tokens with a configurable expiration window (default: 30 minutes).
* **Protected Routes:** Uses FastAPI dependency injection (`Depends`) to validate tokens before granting access to private endpoints.
* **CORS Enabled:** Pre-configured middleware so a separate frontend application can communicate with the API during local development.
* **Interactive API Docs:** Built-in Swagger UI available out of the box.

---

## Tech Stack

* **Framework:** FastAPI
* **Server:** Uvicorn
* **Authentication:** Python-JOSE (JWT) & FastAPI Security (`OAuth2PasswordBearer`)
* **Password Hashing:** Passlib (`bcrypt`)
* **Validation:** Pydantic

---

## Project Structure

```text
Projects_Demo/
└── FastAPI_projects/
    ├── real_authentication.py          # FastAPI application and auth logic
    └── real_authentication_readme.md   # Project documentation
```

---

## Getting Started

### 1. Clone the repository and navigate to the project folder

```bash
git clone https://github.com
cd Projects_Demo/FastAPI_projects
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install fastapi uvicorn python-jose[cryptography] passlib[bcrypt] pydantic
```

### 4. Set environment variables (Optional for local testing)

```bash
export SECRET_KEY= `"mysecret"`
```

### 5. Run the server

```bash
uvicorn real_authentication:app --reload
```

The API will be live at `http://127.0.0.1:8000`.  
Visit `http://127.0.0` to test endpoints directly in the interactive Swagger UI.

---

## API Endpoints

### `POST /login`
Authenticates a user and returns a JWT bearer token.

**Default Test Credentials:**
* **Username:** `admin`
* **Password:** `1234`

**Request Body:**
```json
{
  "username": "admin",
  "password": "1234"
}
```

**Response (`200 OK`):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

### `GET /secure`
Returns protected server data. Requires a valid JWT in the `Authorization` header.

**Headers:**
```text
Authorization: Bearer `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsImV4cCI6MTc5ODQxMDc1OH0.zGOsnEqucp0FXNcV4xNIGfdpeCY98R3SePgGipufJf0`
```

**Response (`200 OK`):**
```json
{
  "message": "Welcome back, System Administrator!",
  "secret_data": "Server status: Healthy | Active nodes: 12",
  "username": "admin"
}
```

---

## Production Security Checklist

This repository is intended as a learning demo. Before deploying to production, make sure to:
1. **Replace the fallback `SECRET_KEY`:** Always load a strong, cryptographically random key from your environment.
2. **Restrict CORS:** Replace `allow_origins=["*"]` with your actual frontend domain(s).
3. **Use a Real Database:** Replace `FAKE_USERS_DB` with PostgreSQL, MySQL, or another persistent datastore.
4. **Serve over HTTPS:** Always transmit JWTs over encrypted TLS connections.
