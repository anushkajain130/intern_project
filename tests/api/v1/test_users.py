from http import HTTPStatus


# Verify listing endpoint returns an empty collection initially.
# Exercises GET /users with no seeded data.
# Expects HTTP 200 and empty JSON array.
def test_list_users_returns_empty(client):
    response = client.get("/api/v1/users")
    assert response.status_code == HTTPStatus.OK
    assert response.json() == []


# Ensure creating a user persists and prevents duplicates.
# Posts a user payload, then attempts a duplicate.
# Expects 201 for first call and 400 for duplicate.
def test_create_user_persists_record(client):
    payload = {
        "email": "demo@example.com",
        "full_name": "Demo User",
        "is_active": True,
        "password": "SecretPass123",
    }

    response = client.post("/api/v1/users", json=payload)
    assert response.status_code == HTTPStatus.CREATED
    data = response.json()
    assert data["email"] == payload["email"]
    assert "id" in data

    duplicate = client.post("/api/v1/users", json=payload)
    assert duplicate.status_code == HTTPStatus.BAD_REQUEST
