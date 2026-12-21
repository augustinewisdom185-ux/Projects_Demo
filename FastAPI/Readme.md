# FastAPI Learning Practice

A beginner-friendly FastAPI practice script covering `GET` and `POST` endpoints, path and query parameter validation, regex filtering, and nested Pydantic request bodies.

## What's Inside

- **Pydantic Models**: `Address` (nested inside `User`) for structured JSON validation, plus an archived `Users` example kept as reference notes.
- **`GET /`**: Returns a simple welcome JSON response.
- **`GET /about`**: Returns an about message.
- **`GET /users/{user_id}`**: Validates and returns a single integer `user_id` path parameter.
- **`GET /users`**: Requires a `name` query parameter (2–20 characters, letters and spaces only via regex).
- **`GET /items`**: Accepts optional `name` and `price` query parameters with defaults.
- **`POST /create-user`**: Accepts a nested `User` JSON body and returns the created user payload.

## Setup (Ubuntu / Python)

1. Create and activate a virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install FastAPI and Uvicorn:
   ```bash
   pip install fastapi[all] uvicorn
   ```

## Running the App

Save the script as `main.py` (or keep your filename, such as `fast.py`) and start the dev server:

```bash
uvicorn main:app --reload
```

- Interactive Swagger docs: `http://127.0.0`
- OpenAPI schema: `http://127.0.0`

## Example Requests

```bash
# Search user by name
curl "http://127.0.0"

# Get item with query params
curl "http://127.0.0"

# Create user with nested address
curl -X POST "http://127.0.0" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Wisdom",
    "age": 23,
    "address": {
      "city": "Buea",
      "pincode": 123459
    }
  }'
```

## Notes

- This is a learning sandbox with no database persistence yet.
- The `Archived / Reference Notes` block at the bottom of the file keeps earlier draft notes for personal reference.
