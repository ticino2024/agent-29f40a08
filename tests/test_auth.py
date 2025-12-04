"""Auth endpoint tests."""

import uuid

import pytest


@pytest.mark.asyncio
async def test_register_and_login_flow(client):
    email = f"user-{uuid.uuid4()}@example.com"
    register_payload = {
        "email": email,
        "full_name": "Test User",
        "password": "SuperSecret123",
    }
    response = await client.post("/api/v1/auth/register", json=register_payload)
    assert response.status_code == 201

    login_payload = {"email": email, "password": "SuperSecret123"}
    login_response = await client.post("/api/v1/auth/login", json=login_payload)
    assert login_response.status_code == 200
    token_data = login_response.json()
    assert token_data["token_type"] == "bearer"
    assert token_data["access_token"]
