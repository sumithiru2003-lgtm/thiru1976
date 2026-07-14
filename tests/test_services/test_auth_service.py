"""Tests for authentication service."""

import pytest
from datetime import datetime, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.domain.models import Base, User
from app.services.auth_service import AuthService


@pytest.fixture
def session():
    """Create in-memory test database session."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture
def auth_service(session):
    """Create auth service instance."""
    return AuthService(session=session, jwt_secret="test_secret_key_12345")


def test_hash_password(auth_service):
    """Test password hashing."""
    password = "testpassword123"
    hashed = auth_service.hash_password(password)
    
    assert hashed != password
    assert len(hashed) > 0


def test_verify_password(auth_service):
    """Test password verification."""
    password = "testpassword123"
    hashed = auth_service.hash_password(password)
    
    assert auth_service.verify_password(password, hashed) is True
    assert auth_service.verify_password("wrongpassword", hashed) is False


def test_authenticate_success(session, auth_service):
    """Test successful authentication."""
    # Create test user
    password = "testpass123"
    hashed = auth_service.hash_password(password)
    user = User(
        id="test-user-1",
        username="test@example.com",
        password_hash=hashed,
        role="operator",
        created_at=datetime.now(timezone.utc).isoformat(),
        updated_at=datetime.now(timezone.utc).isoformat(),
    )
    session.add(user)
    session.commit()
    
    # Authenticate
    authenticated_user = auth_service.authenticate("test@example.com", password)
    assert authenticated_user is not None
    assert authenticated_user.username == "test@example.com"


def test_authenticate_failure(session, auth_service):
    """Test failed authentication."""
    # Create test user
    password = "testpass123"
    hashed = auth_service.hash_password(password)
    user = User(
        id="test-user-1",
        username="test@example.com",
        password_hash=hashed,
        role="operator",
        created_at=datetime.now(timezone.utc).isoformat(),
        updated_at=datetime.now(timezone.utc).isoformat(),
    )
    session.add(user)
    session.commit()
    
    # Wrong password
    authenticated_user = auth_service.authenticate("test@example.com", "wrongpass")
    assert authenticated_user is None
    
    # Wrong username
    authenticated_user = auth_service.authenticate("wrong@example.com", password)
    assert authenticated_user is None


def test_generate_token(session, auth_service):
    """Test JWT token generation."""
    user = User(
        id="test-user-1",
        username="test@example.com",
        password_hash="dummy",
        role="operator",
        created_at=datetime.now(timezone.utc).isoformat(),
        updated_at=datetime.now(timezone.utc).isoformat(),
    )
    
    token = auth_service.generate_token(user)
    assert isinstance(token, str)
    assert len(token) > 0


def test_verify_token(session, auth_service):
    """Test JWT token verification."""
    user = User(
        id="test-user-1",
        username="test@example.com",
        password_hash="dummy",
        role="operator",
        created_at=datetime.now(timezone.utc).isoformat(),
        updated_at=datetime.now(timezone.utc).isoformat(),
    )
    
    token = auth_service.generate_token(user)
    payload = auth_service.verify_token(token)
    
    assert payload["user_id"] == "test-user-1"
    assert payload["username"] == "test@example.com"
    assert payload["role"] == "operator"
