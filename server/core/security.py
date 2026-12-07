
from datetime import datetime, timedelta, timezone

import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

from server.core.config import settings


# Password hashing configuration
password_hash = PasswordHash.recommended()


# JWT configuration
ALGORITHM = "HS256"


def get_password_hash(password: str) -> str:
    """
    Generate a secure Argon2 password hash.

    The original password is never stored.
    """

    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """
    Verify a supplied password against its stored hash.
    """

    return password_hash.verify(
        plain_password,
        hashed_password,
    )


def create_access_token(
    subject: str,
    expires_delta: timedelta | None = None,
) -> str:
    """
    Create a signed JWT access token.

    The subject identifies the authenticated administrator.
    """

    now = datetime.now(timezone.utc)

    if expires_delta is None:
        expires_delta = timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    expire = now + expires_delta

    payload = {
        "sub": subject,
        "iat": now,
        "exp": expire,
    }

    token = jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=ALGORITHM,
    )

    return token


def decode_access_token(token: str) -> dict | None:
    """
    Verify and decode a JWT access token.

    Returns the decoded payload if valid.
    Returns None if the token is invalid or expired.
    """

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[ALGORITHM],
            options={
                "require": ["sub", "exp"],
            },
        )

        subject = payload.get("sub")

        if not isinstance(subject, str) or not subject:
            return None

        return payload

    except InvalidTokenError:
        return None
