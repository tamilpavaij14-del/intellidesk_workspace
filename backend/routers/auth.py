import os
from functools import lru_cache

import jwt
from dotenv import load_dotenv
from fastapi import HTTPException, Request
from jwt import PyJWKClient

load_dotenv()


@lru_cache
def _jwk_client() -> PyJWKClient:
    supabase_url = os.environ.get("SUPABASE_URL")

    if not supabase_url:
        raise HTTPException(
            status_code=401,
            detail="Supabase URL is missing.",
        )

    return PyJWKClient(
        f"{supabase_url}/auth/v1/.well-known/jwks.json"
    )


def get_current_user(request: Request) -> dict:
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Missing or invalid Authorization header",
        )

    token = auth_header.split(" ", 1)[1]

    try:
        signing_key = _jwk_client().get_signing_key_from_jwt(token)

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["ES256", "RS256"],
            audience="authenticated",
        )

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
        )

    return {
        "user_id": payload["sub"],
        "email": payload.get("email"),
    }