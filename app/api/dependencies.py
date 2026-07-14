"""
API dependencies for dependency injection.
"""

from collections.abc import Generator

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.config import get_settings
from app.domain.errors import AuthenticationError
from app.domain.models import User, get_session_factory
from app.services.auth_service import AuthService

settings = get_settings()
security = HTTPBearer()


def get_db() -> Generator[Session, None, None]:
    """
    Get database session.

    Yields:
        SQLAlchemy session
    """
    session_factory = get_session_factory()
    session = session_factory()
    try:
        yield session
    finally:
        session.close()


def get_auth_service(session: Session = Depends(get_db)) -> AuthService:
    """
    Get auth service instance.

    Args:
        session: Database session

    Returns:
        AuthService instance
    """
    return AuthService(
        session=session,
        jwt_secret=settings.jwt_secret,
        jwt_algorithm="HS256",
        jwt_expiration_hours=24
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth_service: AuthService = Depends(get_auth_service)
) -> User:
    """
    Get current authenticated user from JWT token.

    Args:
        credentials: HTTP authorization credentials
        auth_service: Auth service instance

    Returns:
        Current user

    Raises:
        HTTPException: If authentication fails
    """
    token = credentials.credentials
    try:
        payload = auth_service.verify_token(token)
        user_id = payload["user_id"]
        user = auth_service.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        return user
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )


def require_auth(current_user: User = Depends(get_current_user)) -> User:
    """
    Require authentication for protected endpoints.

    Args:
        current_user: Current authenticated user

    Returns:
        Current user
    """
    return current_user
