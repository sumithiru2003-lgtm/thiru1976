"""
Record trace API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, require_auth
from app.api.schemas.records import RecordTraceDetail
from app.domain.models import User
from app.services.record_trace_service import RecordTraceService

router = APIRouter()


@router.get("/{trace_id}", response_model=RecordTraceDetail)
def get_record_trace(
    trace_id: str,
    session: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Get full record processing trace.

    Args:
        trace_id: Record trace identifier
        session: Database session
        current_user: Current authenticated user

    Returns:
        Complete record trace with source, validation, enrichment, rules, thresholds, disposition, lineage

    Raises:
        HTTPException: 404 if record not found
    """
    record_trace_service = RecordTraceService(session)
    trace_detail = record_trace_service.get_record_trace(trace_id)

    if not trace_detail:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Record {trace_id} not found"
        )

    return trace_detail
