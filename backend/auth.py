
import logging
import os
from functools import lru_cache

import jwt
from dotenv import load_dotenv
from fastapi import HTTPException, Request
from jwt import PyJWKClient, PyJWKClientConnectionError

load_dotenv()

logger = logging.getLogger(__name__)


@lru_cache
def _jwk_client() -> PyJWKClient:
    return PyJWKClient(
        f"{os.environ['SUPABASE_URL']}/auth/v1/.well-known/jwks.json"
    )


def get_access_token(request: Request) -> str:
    """Extract the bearer token from the Authorization header."""
    scheme, _, token = request.headers.get(
        "Authorization", ""
    ).partition(" ")

    if scheme.lower() != "bearer" or not token:
        raise HTTPException(
            status_code=401,
            detail="Missing or invalid Authorization header",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return token


def get_current_user(request: Request) -> dict:
    token = get_access_token(request)

    try:
        signing_key = _jwk_client().get_signing_key_from_jwt(token)

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["ES256", "RS256"],
            audience="authenticated",
        )

    except PyJWKClientConnectionError:
        logger.exception("Could not fetch Supabase signing keys")
        raise HTTPException(
            status_code=503,
            detail="Could not verify your session right now. Please retry.",
        )

    except Exception as exc:
        logger.info("Rejected a token: %s", exc)
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {
        "user_id": payload["sub"],
        "email": payload.get("email"),
    }
