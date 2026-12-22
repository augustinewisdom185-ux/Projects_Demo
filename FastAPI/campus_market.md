# 🛒 Molyko Campus MarketPlace API

A fast, lightweight RESTful API built with **FastAPI** and **Pydantic** for listing, browsing, and searching student marketplace items in Molyko, Buea.

![Python](https://shields.io)
![FastAPI](https://shields.io)
![Pydantic](https://shields.io)

---

## ✨ Features

* **Strict Input Validation:** Enforces character, length, regex, and numeric constraints using nested Pydantic models (`Product` and `Seller`).
* **Product Management:** Create and retrieve marketplace listings with embedded seller contact details.
* **Pagination & Filtering:** Built-in support for `skip`, `limit`, and `max_price` query parameters.
* **Seller Search:** Case-insensitive search endpoint to retrieve all items listed by a specific seller.
* **Auto-Generated API Docs:** Interactive Swagger UI and ReDoc documentation out of the box.

---

## 🛠️ Tech Stack

* **Framework:** FastAPI
* **Validation:** Pydantic
* **Server:** Uvicorn (ASGI)
* **Storage:** In-memory list (`items_db`) — *PostgreSQL integration planned*

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com
cd molyko-campus-marketplace-api
```

### 2. Create and activate a virtual environment (Ubuntu/Linux)
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install fastapi uvicorn
```

### 4. Start the development server
```bash
uvicorn main:app --reload
```
*(Replace `main` with your filename if different)*

The API will run locally at: **`http://127.0.0.1:8000`**

---

## 📖 Interactive API Documentation

Once the server is running, test endpoints directly in your browser:

* **Swagger UI:** `http://127.0.0`
* **ReDoc:** `http://127.0.0`

---

## 📌 API Endpoints

### 1. Create a Product
* **Endpoint:** `POST /products`
* **Description:** Validates and stores a new product listing along with seller details.

**Request Body:**
```json
{
  "title": "HP EliteBook 840",
  "price": 150000,
  "condition": "Used - Like New",
  "seller": {
    "name": "John Doe",
    "quarter": "Molyko",
    "phone": 670000000
  }
}
```

**Validation Rules:**

| Field | Type | Constraints |
| :--- | :--- | :--- |
| `title` | `string` | 2–30 chars; letters, numbers, and spaces only (`^[a-zA-Z0-9 ]+$`) |
| `price` | `float` | Must be greater than `0` |
| `condition` | `string` | 2–20 chars |
| `seller.name` | `string` | 2–20 chars; letters and single spaces only (`^[a-zA-Z]+(?: [a-zA-Z]+)*$`) |
| `seller.quarter` | `string` | 2–30 chars |
| `seller.phone` | `integer` | Positive integer (`> 0`) |

---

### 2. Get All Products (Pagination & Price Filter)
* **Endpoint:** `GET /products`
* **Query Parameters:**
  * `skip` *(int, default: `0`)* — Number of records to skip (`>= 0`)
  * `limit` *(int, default: `10`)* — Maximum records to return (`1`–`50`)
  * `max_price` *(float, optional)* — Filter items priced at or below this value (`> 0`)

**Example:**
```http
GET /products?skip=0&limit=5&max_price=200000
```

---

### 3. Get a Single Product
* **Endpoint:** `GET /products/{product_id}`
* **Path Parameters:**
  * `product_id` *(int, required)* — ID of the product (`>= 1`)

**Example:**
```http
GET /products/1
```

---

### 4. Search Products by Seller
* **Endpoint:** `GET /sellers/search`
* **Query Parameters:**
  * `name` *(string, required)* — Seller's full name (2–20 chars, letters and single spaces only). Case-insensitive.

**Example:**
```http
GET /sellers/search?name=John%20Doe
```

---

## 🗺️ Roadmap

- [ ] Replace temporary `items_db` memory list with **PostgreSQL**
- [ ] Add `PUT`/`PATCH` and `DELETE` endpoints for managing listings
- [ ] Add JWT authentication for seller accounts
- [ ] Add image upload support for product listings

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).
