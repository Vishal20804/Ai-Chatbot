
from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy",
        "message": "Server is running"
    }


def test_create_chat():
    response = client.post("/api/chats")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert "id" in data["chat"]
    assert data["chat"]["title"] == "New Chat"


def test_get_all_chats():
    response = client.get("/api/chats")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert isinstance(data["chats"], list)


def test_get_chat_history():
    # Create a new chat
    create_response = client.post("/api/chats")

    chat_id = create_response.json()["chat"]["id"]

    # Fetch chat history
    response = client.get(
        f"/api/chats/{chat_id}/messages"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["chat_id"] == chat_id
    assert isinstance(data["messages"], list)


def test_get_chat_history_invalid_id():
    response = client.get("/api/chats/999999/messages")

    assert response.status_code == 404

    data = response.json()

    assert data["detail"] == "Chat session not found"
