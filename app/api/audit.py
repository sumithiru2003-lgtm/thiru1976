"""
Audit and lineage API endpoints.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, require_auth
from app.api.schemas.audit import AuditRunDetail
from app.domain.models import User
from app.services.record_trace_service import RecordTraceService

router = APIRouter()


@router.get("/{run_id}", response_model=AuditRunDetail)
def get_audit_detail(
    run_id: str,
    session: Session = Depends(get_db),
    current_user: User = Depends(require_auth)
):
    """
    Get audit and metadata publication detail for a run.

    Args:
        run_id: Run identifier
        session: Database session
        current_user: Current authenticated user

    Returns:
        Audit detail with audit_events, metadata_publications, access_events
    """
    record_trace_service = RecordTraceService(session)
    audit_detail = record_trace_service.get_audit_detail(run_id)
    return audit_detail
