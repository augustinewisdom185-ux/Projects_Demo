# Nexus Workspace — FastAPI JWT Authentication App

A full-stack authentication demo combining a **FastAPI** JWT backend with a responsive, zero-dependency **HTML/CSS/JavaScript** frontend workspace.

## Features

- **JWT Authentication (`HS256`):** Secure token generation and verification with configurable expiration windows.
- **Password Hashing:** Uses `passlib` with `bcrypt` for password verification.
- **CORS Configured:** Pre-configured `CORSMiddleware` to connect the local frontend server (`port 5500`) to the FastAPI backend (`port 5000`).
- **Responsive Multi-Page Frontend:**
  - **Login View:** Password visibility toggle, client-side validation, loading states, and *"Keep me signed in"* (`localStorage` vs. `sessionStorage`) support.
  - **Dashboard Overview:** Fetches live protected data from `GET /secure` and measures API response latency.
  - **Nodes & Services:** Responsive infrastructure status table.
  - **Security & JWT:** Displays the active Bearer token with one-click clipboard copy.
  - **Account Settings:** Dynamic profile display name and avatar updates.

---

## Project Structure

```text
.
├── authentication.py          # FastAPI backend API (login & protected routes)
└── index.html       # Single-file responsive frontend (Login + Workspace)
```

---

## Getting Started

### 1. Prerequisites

Make sure you have Python 3.10+ installed, then install the required backend dependencies:

```bash
pip install fastapi uvicorn python-jose[cryptography] passlib[bcrypt] "bcrypt==4.0.1"
```

### 2. Start the FastAPI Backend (Port `5000`)

In your first terminal, start the Uvicorn server on port `5000`:

```bash
uvicorn authentication:app --reload --port 5000
```

- API Base URL: `http://127.0.0.1:5000`
- Interactive Swagger Docs: `http://127.0.0\docs`

### 3. Start the Frontend Server (Port `5500`)

In a second terminal inside the project directory, serve `index.html` over HTTP (avoid opening via `file://` so browser CORS and `fetch()` requests work properly):

```bash
python3 -m http.server 5500
```

Open **`http://127.0.0.1:5500`** in your browser.

---

## Default Test Credentials

| Field | Value |
| :--- | :--- |
| **Username** | `admin` |
| **Password** | `1234` |

---

## API Endpoints

| Method | Endpoint | Auth Required | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/login` | No | Validates credentials and returns a Bearer JWT `access_token`. |
| `GET` | `/secure` | Yes (`Bearer`) | Returns protected welcome message and server node status. |

---

## Configuration & Security Notes

- **Secret Key:** Set a strong `SECRET_KEY` environment variable before deploying to production:
  ```bash
  export SECRET_KEY="your-secure-random-secret-key"
  ```
- **CORS Origins:** Update `allow_origins` in `main.py` to match your deployed frontend domain instead of local development ports.
- **Database:** Replace the in-memory `FAKE_USERS_DB` dictionary with a persistent database (e.g., PostgreSQL or SQLite) for production use.
