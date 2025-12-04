"""Agent integration tests."""

import uuid

import pytest

from app.services import agent as agent_service


async def authenticate(client) -> dict[str, str]:
    email = f"agent-{uuid.uuid4()}@example.com"
    payload = {"email": email, "full_name": "Agent User", "password": "AgentPass123"}
    await client.post("/api/v1/auth/register", json=payload)
    login_resp = await client.post(
        "/api/v1/auth/login", json={"email": email, "password": "AgentPass123"}
    )
    token = login_resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_agent_invoke_returns_content(client, monkeypatch):
    headers = await authenticate(client)

    project_resp = await client.post(
        "/api/v1/projects/",
        json={"name": "Hermes", "description": "AI agent delivery"},
        headers=headers,
    )
    project_id = project_resp.json()["id"]

    board_resp = await client.post(
        "/api/v1/boards/",
        json={"name": "Insights", "project_id": project_id},
        headers=headers,
    )
    board_id = board_resp.json()["id"]

    column_resp = await client.post(
        "/api/v1/boards/columns",
        json={"name": "Doing", "position": 0, "board_id": board_id},
        headers=headers,
    )
    column_id = column_resp.json()["id"]

    await client.post(
        "/api/v1/tasks/",
        json={
            "title": "Compile metrics",
            "project_id": project_id,
            "column_id": column_id,
            "status": "in_progress",
        },
        headers=headers,
    )

    class DummyExecutor:
        def __init__(self, **kwargs):
            self.response = "Analytics look strong."

        async def ainvoke(self, inputs):
            return {"output": self.response}

    monkeypatch.setattr(agent_service, "AgentExecutor", DummyExecutor)
    monkeypatch.setattr(agent_service, "_build_llm", lambda callbacks=None: object())
    monkeypatch.setattr(
        agent_service,
        "create_tool_calling_agent",
        lambda llm, tools, prompt: object(),
    )

    resp = await client.post(
        "/api/v1/agent/invoke",
        json={"prompt": "How is Hermes progressing?"},
        headers=headers,
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["content"]
    assert body["conversation_id"]
