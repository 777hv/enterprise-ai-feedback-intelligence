from datetime import datetime, timedelta, timezone

import jwt
import pytest
from jwt.exceptions import InvalidTokenError

from feedback_intelligence.auth import TOKEN_AUDIENCE, TOKEN_ISSUER, get_token_user_id

TEST_SECRET = "test-secret-for-feedback-api-tests-only"


def make_test_token(expires_in_seconds: int) -> str:
    return jwt.encode(
        {
            "sub": "42",
            "exp": datetime.now(timezone.utc) + timedelta(seconds=expires_in_seconds),
            "iss": TOKEN_ISSUER,
            "aud": TOKEN_AUDIENCE,
        },
        TEST_SECRET,
        algorithm="HS256",
    )


def test_valid_token_returns_user_id() -> None:
    assert get_token_user_id(make_test_token(60), TEST_SECRET) == 42


def test_expired_token_is_rejected() -> None:
    with pytest.raises(InvalidTokenError):
        get_token_user_id(make_test_token(-60), TEST_SECRET)


def test_token_signed_with_another_key_is_rejected() -> None:
    with pytest.raises(InvalidTokenError):
        get_token_user_id(make_test_token(60), "different-test-key-for-feedback-api")
