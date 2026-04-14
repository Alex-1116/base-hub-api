def test_health_check(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_register_user(client):
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "test@test.com", "password": "password123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@test.com"
    assert "id" in data
    assert data["is_active"] is True

def test_register_existing_user(client):
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "test@test.com", "password": "password123"}
    )
    assert response.status_code == 400
    assert response.json() == {"code": 400, "message": "The user with this email already exists in the system."}

def test_login_success(client):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "test@test.com", "password": "password123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_failure(client):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "test@test.com", "password": "wrongpassword"}
    )
    assert response.status_code == 400
    assert response.json() == {"code": 400, "message": "Incorrect email or password"}

def test_get_current_user(client):
    # First login to get token
    login_response = client.post(
        "/api/v1/auth/login",
        data={"username": "test@test.com", "password": "password123"}
    )
    token = login_response.json()["access_token"]

    # Use token to get current user info
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@test.com"
    assert "id" in data

def test_get_current_user_unauthorized(client):
    response = client.get("/api/v1/users/me")
    assert response.status_code == 401
    assert response.json() == {"code": 401, "message": "Not authenticated"}
