"""
Authentication request and response schemas.
"""

from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    """Login request schema."""
    username: EmailStr
    password: str


class UserResponse(BaseModel):
    """User response schema (excludes password_hash)."""
    user_id: str
    username: str
    role: str

    class Config:
        from_attributes = True


class LoginResponse(BaseModel):
    """Login response schema."""
    access_token: str
    token_type: str
    user: UserResponse
