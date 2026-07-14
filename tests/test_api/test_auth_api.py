"""Tests for authentication API endpoints."""

import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.domain.models import Base, User
from app.api.dependencies import get_db
from app.services.auth_service import AuthService


@pytest.fixture
def test_db():
    """Create test database."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    return SessionLocal


@pytest.fixture
def test_user(test_db):
    """Create test user."""
    session = test_db()
    auth_service = AuthService(session=session, jwt_secret="test_secret")
    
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
    session.close()
    
    return {"username": "test@example.com", "password": password}


@pytest.fixture
def client(test_db):
    """Create test client with test database."""
    def override_get_db():
        session = test_db()
        try:
            yield session
        finally:
            session.close()
    
    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


def test_login_success(client, test_user):
    """Test successful login."""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": test_user["username"],
            "password": test_user["password"]
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "user" in data
    assert data["user"]["username"] == test_user["username"]


def test_login_invalid_credentials(client, test_user):
    """Test login with invalid credentials."""
    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": test_user["username"],
            "password": "wrongpassword"
        }
    )
    
    assert response.status_code == 401
