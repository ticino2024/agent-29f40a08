"""Task API integration tests."""

import uuid

import pytest


async def authenticate(client) -> dict[str, str]:
    email = f"owner-{uuid.uuid4()}@example.com"
    payload = {"email": email, "full_name": "Owner", "password": "StrongPass123"}
    await client.post("/api/v1/auth/register", json=payload)
    login_resp = await client.post(
        "/api/v1/auth/login", json={"email": email, "password": "StrongPass123"}
    )
    token = login_resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_task_crud_flow(client):
    headers = await authenticate(client)

    project_resp = await client.post(
        "/api/v1/projects/",
        json={"name": "Apollo", "description": "Moon mission"},
        headers=headers,
    )
    assert project_resp.status_code == 201
    project_id = project_resp.json()["id"]

    board_resp = await client.post(
        "/api/v1/boards/",
        json={"name": "Delivery Board", "project_id": project_id},
        headers=headers,
    )
    board_id = board_resp.json()["id"]

    column_resp = await client.post(
        "/api/v1/boards/columns",
        json={"name": "In Progress", "position": 1, "board_id": board_id},
        headers=headers,
    )
    column_id = column_resp.json()["id"]

    task_payload = {
        "title": "Draft architecture",
        "description": "Outline services",
        "project_id": project_id,
        "column_id": column_id,
        "status": "in_progress",
    }
    task_resp = await client.post("/api/v1/tasks/", json=task_payload, headers=headers)
    assert task_resp.status_code == 201
    task_id = task_resp.json()["id"]

    list_resp = await client.get("/api/v1/tasks/", headers=headers)
    assert list_resp.status_code == 200
    assert any(task["id"] == task_id for task in list_resp.json())
