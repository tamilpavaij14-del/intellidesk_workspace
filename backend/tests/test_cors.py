import os

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

ALLOWED = os.environ.get(
    "CORS_ORIGINS",
    "http://localhost:3000"
).split(",")[0].strip()


def test_the_frontend_origin_is_allowed():
    response = client.get(
        "/health",
        headers={"Origin": ALLOWED}
    )

    assert response.headers["access-control-allow-origin"] == ALLOWED


def test_other_origins_are_not_allowed():
    response = client.get(
        "/health",
        headers={"Origin": "https://evil.example"}
    )

    assert "access-control-allow-origin" not in response.headers


def test_the_browsers_preflight_for_the_chat_call_is_allowed():
    response = client.options(
        "/api/chat",
        headers={
            "Origin": ALLOWED,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "authorization,content-type",
        },
    )

    assert response.status_code == 200

    assert response.headers["access-control-allow-origin"] == ALLOWED

    assert "authorization" in response.headers[
        "access-control-allow-headers"
    ].lower()