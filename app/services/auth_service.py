"""
Authentication service with bcrypt password hashing and JWT token generation.
"""

from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from sqlalchemy.orm import Session

from app.domain.errors import AuthenticationError
from app.domain.models import User


class AuthService:
    """Authentication service for password hashing and JWT generation."""

    def __init__(self, session: Session, jwt_secret: str, jwt_algorithm: str = "HS256", jwt_expiration_hours: int = 24):
        """
        Initialize auth service.

        Args:
            session: SQLAlchemy session
            jwt_secret: Secret key for JWT signing
            jwt_algorithm: JWT signing algorithm (default: HS256)
            jwt_expiration_hours: JWT token expiration in hours (default: 24)
        """
        self.session = session
        self.jwt_secret = jwt_secret
        self.jwt_algorithm = jwt_algorithm
        self.jwt_expiration_hours = jwt_expiration_hours

    def hash_password(self, password: str) -> str:
        """
        Hash password using bcrypt.

        Args:
            password: Plain text password

        Returns:
            Bcrypt hashed password
        """
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
        return hashed.decode("utf-8")

    def verify_password(self, password: str, password_hash: str) -> bool:
        """
        Verify password against stored hash.

        Args:
            password: Plain text password
            password_hash: Stored bcrypt hash

        Returns:
            True if password matches hash
        """
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))

    def authenticate(self, username: str, password: str) -> User | None:
        """
        Authenticate user with username and password.

        Args:
            username: Username (email)
            password: Plain text password

        Returns:
            User object if authentication succeeds, None otherwise
        """
        user = self.session.query(User).filter(User.username == username).first()
        if not user:
            return None
        if not self.verify_password(password, user.password_hash):
            return None
        return user

    def generate_token(self, user: User) -> str:
        """
        Generate JWT token for authenticated user.

        Args:
            user: User object

        Returns:
            JWT token string
        """
        payload = {
            "user_id": str(user.id),
            "username": user.username,
            "role": user.role,
            "exp": datetime.now(timezone.utc) + timedelta(hours=self.jwt_expiration_hours),
            "iat": datetime.now(timezone.utc),
        }
        token = jwt.encode(payload, self.jwt_secret, algorithm=self.jwt_algorithm)
        return token

    def verify_token(self, token: str) -> dict:
        """
        Verify and decode JWT token.

        Args:
            token: JWT token string

        Returns:
            Decoded token payload

        Raises:
            AuthenticationError: If token is invalid or expired
        """
        try:
            payload = jwt.decode(token, self.jwt_secret, algorithms=[self.jwt_algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            raise AuthenticationError("Token has expired")
        except jwt.InvalidTokenError:
            raise AuthenticationError("Invalid token")

    def get_user_by_id(self, user_id: str) -> User | None:
        """
        Get user by ID.

        Args:
            user_id: User ID (string)

        Returns:
            User object or None if not found
        """
        return self.session.query(User).filter(User.id == user_id).first()
