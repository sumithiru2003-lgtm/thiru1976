"""
Authentication API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_auth_service, get_db
from app.api.schemas.auth import LoginRequest, LoginResponse, UserResponse
from app.services.auth_service import AuthService

router = APIRouter()


@router.post("/login", response_model=LoginResponse)
def login(
    request: LoginRequest,
    session: Session = Depends(get_db),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Authenticate user and return JWT token.

    Args:
        request: Login request with username and password
        session: Database session
        auth_service: Authentication service

    Returns:
        LoginResponse with access_token and user info

    Raises:
        HTTPException: 401 if authentication fails
    """
    user = auth_service.authenticate(request.username, request.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    token = auth_service.generate_token(user)

    user_response = UserResponse(
        user_id=user.id,
        username=user.username,
        role=user.role
    )

    return LoginResponse(
        access_token=token,
        token_type="bearer",
        user=user_response
    )
