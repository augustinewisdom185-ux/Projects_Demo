# FastAPI + SQLAlchemy 2.0 Todo API

A clean, modern RESTful Todo API built with **FastAPI**, **SQLAlchemy 2.0**, and **Pydantic v2**. This project demonstrates type-safe ORM modeling (`Mapped` & `mapped_column`), modern `select()` querying, dependency-injected database sessions, and automatic interactive API documentation.

## Features

- **SQLAlchemy 2.0 ORM:** Uses `DeclarativeBase`, `Mapped[]`, `mapped_column()`, and modern `select()` statements.
- **Pydantic v2 Validation:** Separates request (`TodoCreate`) and response (`TodoResponse`) schemas using `ConfigDict(from_attributes=True)`.
- **Clean Dependency Injection:** Manages SQLite database sessions safely per request via `Annotated[Session, Depends(get_db)]`.
- **Pagination Support:** Built-in `skip` and `limit` query parameters on `GET` endpoints.
- **Interactive Docs:** Automatic Swagger UI (`/docs`) and ReDoc (`/redoc`).

## Tech Stack

- **Python** 3.10+
- **FastAPI**
- **SQLAlchemy** 2.0+
- **Pydantic** v2+
- **Uvicorn** (ASGI server)
- **SQLite** (local database)

## Getting Started

### 1. Clone the repository
```bash
git clone https://github.com
cd fastapi-sqlalchemy-todo-api
```

### 2. Create and activate a virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install fastapi[all] uvicorn sqlalchemy pydantic
```

### 4. Run the server
If your file is named `main.py`:
```bash
uvicorn main:app --reload
```
*(If you kept the filename `fast.py`, run `uvicorn fast:app --reload` instead.)*

The API will be live at `http://127.0.0.1:8000`.

## API Endpoints

| Method | Endpoint | Description | Status Code |
| :--- | :--- | :--- | :--- |
| `POST` | `/todos/` | Create a new todo item | `201 Created` |
| `GET` | `/todos/` | Retrieve a paginated list of todos (`?skip=0&limit=100`) | `200 OK` |

### Example Request (`POST /todos/`)
```json
{
  "title": "Push FastAPI project to GitHub",
  "completed": false
}
```

### Example Response (`201 Created`)
```json
{
  "id": 1,
  "title": "Push FastAPI project to GitHub",
  "completed": false
}
```

## Interactive API Documentation

Once the server is running, open your browser to test the endpoints directly:
- **Swagger UI:** [http://127.0.0](http://127.0.0)
- **ReDoc:** [http://127.0.0](http://127.0.0)
