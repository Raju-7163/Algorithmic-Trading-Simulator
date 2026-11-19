from datetime import timedelta

import pytest
from jose import JWTError

from src.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)


def test_password_hashing():
    password = "StrongPassword123"

    hashed_password = hash_password(password)

    assert hashed_password != password
    assert verify_password(password, hashed_password)


def test_wrong_password():
    password = "StrongPassword123"

    hashed_password = hash_password(password)

    assert not verify_password(
        "WrongPassword123",
        hashed_password
    )


def test_create_access_token():
    token = create_access_token(
        data={"sub": "1"}
    )

    assert isinstance(token, str)


def test_decode_access_token():
    token = create_access_token(
        data={"sub": "1"}
    )

    payload = decode_access_token(token)

    assert payload["sub"] == "1"
    assert "exp" in payload


def test_expired_access_token():
    token = create_access_token(
        data={"sub": "1"},
        expires_delta=timedelta(seconds=-1)
    )

    with pytest.raises(JWTError):
        decode_access_token(token)


def test_invalid_access_token():
    with pytest.raises(JWTError):
        decode_access_token("invalid.token.value")