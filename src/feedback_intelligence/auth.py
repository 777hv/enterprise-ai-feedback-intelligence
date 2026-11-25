import os
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError

TOKEN_ISSUER = "feedback-intelligence"
TOKEN_AUDIENCE = "feedback-api"
bearer_scheme = HTTPBearer(auto_error=False)


def get_token_user_id(token: str, secret: str) -> int:
    claims = jwt.decode(
        token,
        secret,
        algorithms=["HS256"],
        issuer=TOKEN_ISSUER,
        audience=TOKEN_AUDIENCE,
        options={"require": ["sub", "exp", "iss", "aud"]},
    )
    subject = claims["sub"]
    if not isinstance(subject, str) or len(subject) > 10 or not (
        subject.isascii() and subject.isdecimal()
    ):
        raise InvalidTokenError("Invalid user ID.")

    user_id = int(subject)
    if not 1 <= user_id <= 2_147_483_647:
        raise InvalidTokenError("Invalid user ID.")

    return user_id

def require_user_id(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(bearer_scheme)
    ],
) -> int:
    if credentials is not None:
        secret = os.environ.get("AUTH_JWT_SECRET", "")
        if len(secret.encode("utf-8")) < 32:
            raise HTTPException(status_code=503, detail="Authentication is unavailable.")

        try:
            return get_token_user_id(credentials.credentials, secret)
        except InvalidTokenError:
            pass

    raise HTTPException(
        status_code=401,
        detail="A valid bearer token is required.",
        headers={"WWW-Authenticate": "Bearer"},
    )
