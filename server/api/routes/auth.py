
from fastapi import APIRouter, HTTPException, status

from server.api.dependencies import (
    CurrentAdmin,
    DatabaseSession,
)
from server.schemas.auth import (
    AdminLogin,
    AdminResponse,
    Token,
)
from server.services.auth_service import AuthService


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/login",
    response_model=Token,
)
def login(
    login_data: AdminLogin,
    db: DatabaseSession,
) -> Token:
    auth_service = AuthService(db)

    try:
        return auth_service.login(
            email=str(login_data.email),
            password=login_data.password,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        ) from error


@router.get(
    "/me",
    response_model=AdminResponse,
)
def get_admin_profile(
    current_admin: CurrentAdmin,
) -> AdminResponse:
    return current_admin
