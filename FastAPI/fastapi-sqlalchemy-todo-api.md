# FastAPI SQLAlchemy 2.0 Todo CRUD API

A clean, modern REST API for managing Todo items built with **FastAPI**, **SQLAlchemy 2.0**, **Pydantic v2**, and **SQLite**. The previous code base and `.md` file was edited to this.

---

## Features

- **Full CRUD Operations**: Create, Read (all and single by ID), Update (`PUT` full replacement & `PATCH` partial update), and Delete todos.
- **SQLAlchemy 2.0 Style**: Uses `DeclarativeBase`, `Mapped`, `mapped_column`, `select()`, and `db.get()`.
- **Pydantic v2 Validation**: Separate request/response schemas (`TodoCreate`, `TodoUpdate`, `TodoResponse`) with `ConfigDict(from_attributes=True)`.
- **Dependency Injection**: Clean per-request database session management via `Annotated[Session, Depends(get_db)]`.
- **Interactive API Docs**: Built-in Swagger UI and ReDoc documentation out of the box.

---

## Tech Stack

- **Framework**: FastAPI
- **ORM**: SQLAlchemy 2.0
- **Validation**: Pydantic v2
- **Database**: SQLite (`todos.db`)

---

## Setup & Installation

1. **Create and activate a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install "fastapi[standard]" sqlalchemy
   ```

3. **Save your application code** as `main.py` and run the development server:
   ```bash
   fastapi dev main.py
   ```
   The API will be available at `http://127.0.0.1:8000`.

---

## Interactive Documentation

Once the server is running, explore and test all endpoints directly in your browser:

- **Swagger UI**: `http://127.0.0.1:8000/docs`
- **ReDoc**: `http://127.0.0.1:8000/redoc`

---

## Database Model (`Todo`)

Stored in the `todos` SQLite table (`todos.db`, created automatically on startup):

| Column | Type | Constraints / Default | Description |
| :--- | :--- | :--- | :--- |
| `id` | `Integer` | Primary Key, Indexed | Unique identifier for the todo item |
| `title` | `String(255)` | Required, Indexed | Title or description of the task |
| `completed` | `Boolean` | Default: `False` | Completion status of the task |

---

## API Endpoints

| Method | Endpoint | Description | Success Status |
| :--- | :--- | :--- | :--- |
| `POST` | `/todos/` | Create a new todo item | `201 Created` |
| `GET` | `/todos/` | Retrieve a paginated list of todos (`skip`, `limit`) | `200 OK` |
| `GET` | `/todos/{todo_id}` | Retrieve a single todo by its ID | `200 OK` |
| `PUT` | `/todos/{todo_id}` | Replace an entire existing todo item | `200 OK` |
| `PATCH` | `/todos/{todo_id}` | Partially update one or more fields of a todo | `200 OK` |
| `DELETE` | `/todos/{todo_id}` | Delete a todo item by its ID | `204 No Content` |

---

## Example Requests & Responses

### 1. Create a Todo (`POST /todos/`)
**Request Body:**
```json
{
  "title": "Learn FastAPI CRUD",
  "completed": false
}
```
**Response (`201 Created`):**
```json
{
  "id": 1,
  "title": "Learn FastAPI CRUD",
  "completed": false
}
```

### 2. List Todos (`GET /todos/?skip=0&limit=100`)
**Response (`200 OK`):**
```json
[
  {
    "id": 1,
    "title": "Learn FastAPI CRUD",
    "completed": false
  }
]
```

### 3. Get Single Todo (`GET /todos/1`)
**Response (`200 OK`):**
```json
{
  "id": 1,
  "title": "Learn FastAPI CRUD",
  "completed": false
}
```
*Returns `404 Not Found` (`{"detail": "Todo not found"}`) if the ID does not exist.*

### 4. Full Replace (`PUT /todos/1`)
Requires all fields from `TodoCreate`:
```json
{
  "title": "Master FastAPI CRUD",
  "completed": true
}
```

### 5. Partial Update (`PATCH /todos/1`)
Send only the fields you want to modify (`exclude_unset=True` preserves existing values):
```json
{
  "completed": true
}
```

### 6. Delete a Todo (`DELETE /todos/1`)
Returns an empty body with status `204 No Content` upon success, or `404 Not Found` if the todo does not exist.

---

## Architecture Notes

- **Session Lifecycle (`get_db` / `DbSession`)**: Opens a fresh SQLAlchemy `Session` per incoming request using a context manager and automatically closes it once the response is sent.
- **SQLite Threading**: `connect_args={"check_same_thread": False}` allows FastAPI's worker threads to safely share the SQLite engine across requests.
- **Safe Partial Updates**: `todo_update.model_dump(exclude_unset=True)` ensures omitted fields in `PATCH` requests do not overwrite existing database columns with `None`.
