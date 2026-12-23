# Learning FastAPI 🚀

A hands-on practice project covering core backend API concepts in **Python** using **FastAPI** and **Pydantic**.

## Concepts Covered

- **Routing & HTTP Status Codes:** Defining `GET` and `POST` endpoints with explicit status codes (`200`, `201`, `401`, `404`).
- **Response Models (`Pydantic`):** Filtering sensitive fields (such as passwords) before returning JSON responses to the client.
- **Error & Custom Exception Handling:** Using built-in `HTTPException` alongside custom exception classes and `@app.exception_handler`.
- **Dependency Injection (`Depends`):** Sharing reusable logic across multiple routes (`/about`, `/profile`, `/dashboard`).
- **Header-Based Authentication:** Protecting routes (`/secure-data`) by validating custom request headers (`token`).
- **HTTP Middleware:** Intercepting incoming requests and outgoing responses to log request paths and measure execution time.

## Project Structure

```text
.
├── fast_1.py        # Main FastAPI application
└── README.md        # Project documentation
```

## Getting Started

### 1. Create and activate a virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies
```bash
pip install "fastapi[all]"
```

### 3. Run the development server
```bash
uvicorn fast_1:app --reload --port 8001
```

### 4. Explore the Interactive API Docs
Open your browser and visit:
- **Swagger UI:** `http://127.0.0`
- **ReDoc:** `http://127.0.0`

## Endpoints Overview

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/user` | Returns user info filtered through `UserResponse` (excludes `password`) |
| `POST` | `/create_user` | Simulates user creation and returns `201 Created` |
| `GET` | `/users` | Returns a structured JSON payload of user data |
| `GET` | `/products/{item_id}` | Fetches product `1` or raises a `404 HTTPException` |
| `GET` | `/user/{number}` | Validates range `0–100` or triggers `UserNotFoundException` |
| `GET` | `/about` | Demonstrates basic dependency injection (`common_logic`) |
| `GET` | `/profile` | Injects current user data via `get_current_user` |
| `GET` | `/dashboard` | Reuses `get_current_user` dependency |
| `GET` | `/secure-data` | Protected route requiring `token: mytoken` in the request header |
