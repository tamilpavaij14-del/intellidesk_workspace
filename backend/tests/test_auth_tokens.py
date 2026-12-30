"""Real token checks against a local stand-in for Supabase's signing-key endpoint."""
import base64
import hashlib
import hmac
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi.testclient import TestClient

import auth
from main import app

KID = "test-key"
client = TestClient(app)


def make_key():
    return ec.generate_private_key(ec.SECP256R1())


def pem(private_key) -> bytes:
    return private_key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
    )


GOOD_KEY = make_key()
OTHER_KEY = make_key()


@pytest.fixture(scope="module")
def jwks_url():
    jwk = json.loads(jwt.algorithms.ECAlgorithm.to_jwk(GOOD_KEY.public_key()))
    body = json.dumps({"keys": [{**jwk, "kid": KID, "alg": "ES256", "use": "sig"}]}).encode()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.fixture(autouse=True)
def supabase_at(jwks_url, monkeypatch):
    async def fake_graph(state):
        return {"messages": [{"role": "assistant", "content": "Hi."}]}

    monkeypatch.setenv("SUPABASE_URL", jwks_url)
    monkeypatch.setattr("routers.chat.run_graph_async", fake_graph)
    auth._jwk_client.cache_clear()
    yield
    auth._jwk_client.cache_clear()


def token(key=GOOD_KEY, aud="authenticated", exp_in=3600):
    claims = {"sub": "user-123", "email": "priya@example.com", "aud": aud, "exp": int(time.time()) + exp_in}
    return jwt.encode(claims, pem(key), algorithm="ES256", headers={"kid": KID})


def post(headers=None):
    return client.post("/api/chat", json={"message": "hi"}, headers=headers or {})


def bearer(value):
    return {"Authorization": f"Bearer {value}"}


def test_a_genuine_token_is_accepted():
    response = post(bearer(token()))
    assert response.status_code == 200 and response.json() == {"reply": "Hi."}


def test_the_verified_identity_comes_from_the_token():
    request = type("R", (), {"headers": bearer(token())})()
    assert auth.get_current_user(request) == {"user_id": "user-123", "email": "priya@example.com"}


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": "Token abc"},
        {"Authorization": "Bearer"},
        {"Authorization": "Bearer not-a-real-token"},
    ],
)
def test_missing_or_malformed_credentials_are_rejected(headers):
    response = post(headers)
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_an_expired_token_is_rejected():
    assert post(bearer(token(exp_in=-60))).status_code == 401


def test_a_token_for_another_audience_is_rejected():
    assert post(bearer(token(aud="something-else"))).status_code == 401


def test_a_token_signed_with_someone_elses_key_is_rejected():
    assert post(bearer(token(key=OTHER_KEY))).status_code == 401


def test_an_unsigned_token_is_rejected():
    claims = {"sub": "user-123", "aud": "authenticated", "exp": int(time.time()) + 3600}
    forged = jwt.encode(claims, key=None, algorithm="none", headers={"kid": KID})
    assert post(bearer(forged)).status_code == 401


def test_the_public_key_cannot_be_used_as_a_shared_secret():
    public_pem = GOOD_KEY.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    claims = {"sub": "user-123", "aud": "authenticated", "exp": int(time.time()) + 3600}

    # PyJWT refuses to sign HS256 with a PEM key, so build the forged token by hand
    def b64(data: bytes) -> bytes:
        return base64.urlsafe_b64encode(data).rstrip(b"=")

    header = b64(json.dumps({"alg": "HS256", "typ": "JWT", "kid": KID}).encode())
    body = b64(json.dumps(claims).encode())
    signature = b64(hmac.new(public_pem, header + b"." + body, hashlib.sha256).digest())
    assert post(bearer((header + b"." + body + b"." + signature).decode())).status_code == 401


def test_an_unreachable_key_server_is_a_503_not_a_401(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "http://127.0.0.1:9")  # nothing listens here
    auth._jwk_client.cache_clear()
    assert post(bearer(token())).status_code == 503