"""
Exception queue API endpoints.
"""


from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, require_auth
from app.api.schemas.exceptions import ExceptionListResponse
from app.domain.models import User
from app.services.run_query_service import RunQueryService

router = APIRouter()


@router.get("", response_model=ExceptionListResponse)
def list_exceptions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    run_id: str | None = None,
    disposition: str | None = None,
    category: str | None = None,
    session: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Get paginated exception queue with filtering.

    Args:
        page: Page number (1-indexed)
        page_size: Number of items per page
        run_id: Optional run_id filter
        disposition: Optional disposition filter (review_required, blocked)
        category: Optional category filter
        session: Database session
        current_user: Current authenticated user

    Returns:
        Paginated exception list
    """
    run_query_service = RunQueryService(session)
    result = run_query_service.list_exceptions(
        page=page,
        page_size=page_size,
        run_id=run_id,
        disposition=disposition,
        category=category
    )
    return result
