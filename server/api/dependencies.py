
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from server.core.config import settings
from server.core.security import decode_access_token
from server.database.connection import get_db
from server.database.repositories.admin_repository import AdminRepository
from server.models.admin import Admin


# Extracts the bearer token from the Authorization header.
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_PREFIX}/auth/login"
)


# Reusable database dependency.
DatabaseSession = Annotated[Session, Depends(get_db)]


# Reusable token dependency.
BearerToken = Annotated[str, Depends(oauth2_scheme)]


def get_current_admin(
    token: BearerToken,
    db: DatabaseSession,
) -> Admin:
    """
    Validate the JWT and retrieve the authenticated administrator.
    """

    unauthorized_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate administrator credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_access_token(token)

    if payload is None:
        raise unauthorized_exception

    subject = payload.get("sub")

    try:
        admin_id = int(subject)
    except (TypeError, ValueError):
        raise unauthorized_exception

    if admin_id <= 0:
        raise unauthorized_exception

    repository = AdminRepository(db)

    admin = repository.get_by_id(admin_id)

    if admin is None:
        raise unauthorized_exception

    return admin


def get_current_active_admin(
    current_admin: Annotated[
        Admin,
        Depends(get_current_admin),
    ],
) -> Admin:
    """
    Ensure the authenticated administrator account is active.
    """

    if not current_admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator account is inactive.",
        )

    return current_admin


# Convenient dependency alias for protected admin endpoints.
CurrentAdmin = Annotated[
    Admin,
    Depends(get_current_active_admin),
]
