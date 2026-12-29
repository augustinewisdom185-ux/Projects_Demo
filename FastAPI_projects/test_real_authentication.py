from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# 1. Test successful login with valid credentials
def test_login_success():
    response = client.post("/login", json={"username": "admin", "password": "1234"})
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


# 2. Test failed login with wrong password
def test_login_invalid_password():
    response = client.post("/login", json={"username": "admin", "password": "wrongpassword"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid username or password"


# 3. Test accessing /secure WITHOUT a token (must fail with 401)
def test_secure_without_token():
    response = client.get("/secure")
    assert response.status_code == 401


# 4. Test accessing /secure WITH a valid Bearer token
def test_secure_with_valid_token():
    # Step A: Log in to get a fresh JWT
    login_response = client.post("/login", json={"username": "admin", "password": "1234"})
    token = login_response.json()["access_token"]

    # Step B: Send the token in the Authorization header
    response = client.get(
        "/secure",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome back, System Administrator!",
        "secret_data": "Server status: Healthy | Active nodes: 12",
        "username": "admin",
    }
