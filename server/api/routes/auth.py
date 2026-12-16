
from fastapi import APIRouter, HTTPException, status

from server.api.dependencies import (
    CurrentAdmin,
    DatabaseSession,
)
from server.schemas.auth import (
    AdminLogin,
    AdminRegistration,
    AdminResponse,
    Token,
)
from server.services.auth_service import AuthService
from fastapi import Request
from server.core.rate_limiter import limiter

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

@router.post(
    "/register",
    response_model=AdminResponse,
    status_code=status.HTTP_201_CREATED,
)
@limiter.limit("5/hour")
def register_admin(
    request: Request,
    registration_data: AdminRegistration,
    db: DatabaseSession,
) -> AdminResponse:
    auth_service = AuthService(db)

    try:
        admin = auth_service.register_admin(registration_data)
        return admin

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        ) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error




@router.get(
    "/me",
    response_model=AdminResponse,
)
def get_admin_profile(
    current_admin: CurrentAdmin,
) -> AdminResponse:
    return current_admin
