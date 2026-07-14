"""
FastAPI application entrypoint.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import audit, auth, exceptions, records, runs
from app.api.middleware import SecurityHeadersMiddleware, setup_cors
from app.config import get_settings
from app.domain.models import init_db

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    
    Runs on startup and shutdown.
    """
    # Startup: Initialize database
    init_db()
    
    # Startup: Validate required settings (JWT_SECRET)
    settings.validate_required_settings()
    
    # Startup: Seed users
    from app.seed import seed_users
    seed_users()

    yield

    # Shutdown: cleanup if needed
    pass


app = FastAPI(
    title="Cleveland-Cliffs Order Hold Enrichment API",
    description="REST API for order hold enrichment workflow",
    version="1.0.0",
    lifespan=lifespan
)

# Setup CORS
cors_origins = settings.cors_origins.split(",") if settings.cors_origins else []
setup_cors(app, cors_origins)

# Add security headers middleware
app.add_middleware(SecurityHeadersMiddleware)

# Register API routers under /api/v1
api_v1_prefix = "/api/v1"

app.include_router(auth.router, prefix=f"{api_v1_prefix}/auth", tags=["Authentication"])
app.include_router(runs.router, prefix=f"{api_v1_prefix}/runs", tags=["Runs"])
app.include_router(exceptions.router, prefix=f"{api_v1_prefix}/exceptions", tags=["Exceptions"])
app.include_router(records.router, prefix=f"{api_v1_prefix}/records", tags=["Records"])
app.include_router(audit.router, prefix=f"{api_v1_prefix}/audit", tags=["Audit"])


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "message": "Cleveland-Cliffs Order Hold Enrichment API",
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "healthy"}
