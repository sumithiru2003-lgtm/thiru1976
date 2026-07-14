"""
Run management API endpoints.
"""


from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, require_auth
from app.api.schemas.runs import RunDetail, RunExecuteRequest, RunExecuteResponse, RunListResponse
from app.domain.models import User
from app.services.dashboard_service import DashboardService
from app.services.run_query_service import RunQueryService

router = APIRouter()


@router.get("", response_model=RunListResponse)
def list_runs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    session: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Get paginated list of runs with optional status filtering.

    Args:
        page: Page number (1-indexed)
        page_size: Number of items per page
        status: Optional status filter
        session: Database session
        current_user: Current authenticated user

    Returns:
        Paginated run list
    """
    dashboard_service = DashboardService(session)
    result = dashboard_service.list_runs(page=page, page_size=page_size, status=status)
    return result


@router.post("/execute", response_model=RunExecuteResponse, status_code=status.HTTP_202_ACCEPTED)
def execute_run(
    request: RunExecuteRequest,
    session: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Initiate new run or rerun execution.

    Args:
        request: Run execution request
        session: Database session
        current_user: Current authenticated user

    Returns:
        Run execution response with run_id
    """
    # This is a placeholder - actual orchestration integration will be in later task
    # For now, return a validation response
    import uuid
    run_id = str(uuid.uuid4())

    return RunExecuteResponse(
        run_id=run_id,
        status="received",
        message="Run execution queued"
    )


@router.get("/{run_id}", response_model=RunDetail)
def get_run_detail(
    run_id: str,
    session: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Get full run detail with stages and metrics.

    Args:
        run_id: Run identifier
        session: Database session
        current_user: Current authenticated user

    Returns:
        Run detail with stages and metrics

    Raises:
        HTTPException: 404 if run not found
    """
    run_query_service = RunQueryService(session)
    run_detail = run_query_service.get_run_detail(run_id)

    if not run_detail:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Run {run_id} not found"
        )

    return run_detail
