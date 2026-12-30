"""Chat route tests with a stand-in user and a stand-in graph (no AI calls)."""
import pytest
from fastapi.testclient import TestClient

from auth import get_current_user
from main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def signed_in():
    app.dependency_overrides[get_current_user] = lambda: {"user_id": "test-user", "email": "t@example.com"}
    yield
    app.dependency_overrides.clear()


def test_chat_returns_reply(monkeypatch):
    async def fake_graph(state):
        return {"messages": [{"role": "assistant", "content": "Hi."}]}

    monkeypatch.setattr("routers.chat.run_graph_async", fake_graph)
    response = client.post("/api/chat", json={"message": "Say hi"})
    assert response.status_code == 200
    assert response.json() == {"reply": "Hi."}


def test_chat_rejects_blank_message():
    assert client.post("/api/chat", json={"message": "   "}).status_code == 422


def test_chat_rejects_missing_message():
    assert client.post("/api/chat", json={}).status_code == 422


def test_chat_returns_500_when_the_workflow_fails(monkeypatch):
    async def boom(state):
        raise RuntimeError("provider down")

    monkeypatch.setattr("routers.chat.run_graph_async", boom)
    assert client.post("/api/chat", json={"message": "hi"}).status_code == 500