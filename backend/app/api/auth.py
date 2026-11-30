from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.services.auth_service import login_user, register_user, logout_user
from app.core.dependencies import get_current_token_payload



router = APIRouter()

@router.post(
    "/auth/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    data: RegisterRequest,
    db: Session = Depends(get_db),
):
    return register_user(
        db=db,
        data=data,
    )


@router.post(
    "/auth/login",
    response_model=TokenResponse,
)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db),
):
    return login_user(
        db=db,
        data=data,
    )   

@router.post(
    "/auth/logout",
    status_code=status.HTTP_204_NO_CONTENT,
)
def logout(
    token_data: dict = Depends(get_current_token_payload),
    db: Session = Depends(get_db),
):
    logout_user(
        db=db,
        jti=token_data["jti"],
        expires_at=token_data["exp"],
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)

