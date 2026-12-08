
def test_valid_login(client):
    # Register a new user
    register_response = client.post(
        "/auth/register",
        json={
            "name": "Test Student",
            "email": "teststudent@example.com",
            "password": "TestPassword123"
        }
    )

    assert register_response.status_code == 201

    # Login using the registered credentials
    login_response = client.post(
        "/auth/login",
        json={
            "email": "teststudent@example.com",
            "password": "TestPassword123"
        }
    )

    assert login_response.status_code == 200

    data = login_response.json()

    assert "token" in data
    assert data["user"]["email"] == "teststudent@example.com"
    assert data["user"]["role"] == "member"
    assert "password" not in data["user"]
    assert "password_hash" not in data["user"]


def test_unauthorized_access(client):
    # Try accessing tasks without a token
    response = client.get("/tasks")

    assert response.status_code == 401
