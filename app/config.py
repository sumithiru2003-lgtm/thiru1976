"""Application configuration using environment variables."""


from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database
    database_url: str = Field(
        default="sqlite:///./workspace/app.db",
        description="SQLite database file path",
    )

    # Authentication
    jwt_secret: str | None = Field(
        default=None,
        description="JWT secret for token signing (REQUIRED in production)",
    )
    jwt_algorithm: str = Field(
        default="HS256",
        description="JWT signing algorithm",
    )
    jwt_expiration_minutes: int = Field(
        default=480,
        description="JWT token expiration in minutes (default 8 hours)",
    )

    # Server
    backend_port: int = Field(
        default=9000,
        description="Backend API port",
    )
    frontend_port: int = Field(
        default=5173,
        description="Frontend application port",
    )

    # CORS
    cors_origins: str = Field(
        default="http://localhost:5173",
        description="Comma-separated CORS allowed origins",
    )

    # Retention
    retention_days: int = Field(
        default=90,
        description="Audit and lineage retention period in days",
    )

    # Logging
    log_level: str = Field(
        default="INFO",
        description="Logging level",
    )

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse comma-separated CORS origins into a list."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    def validate_required_settings(self):
        """Validate that required settings are present.
        
        Should be called at application startup.
        """
        if not self.jwt_secret:
            raise ValueError(
                "JWT_SECRET environment variable is required. "
                "Generate one with: python -c \"import secrets; print(secrets.token_urlsafe(32))\""
            )


def get_settings() -> Settings:
    """Get settings instance."""
    return Settings()


# Global settings instance - will be initialized lazily
_settings: Settings | None = None


def get_settings_cached() -> Settings:
    """Get cached settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


# For backward compatibility - use get_settings_cached() in app code
settings = get_settings_cached()
