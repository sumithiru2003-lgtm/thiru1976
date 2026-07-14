"""
Audit and lineage request and response schemas.
"""

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class AuditEvent(BaseModel):
    """Audit event schema."""
    event_type: str
    stage_name: str | None
    trace_id: str | None
    timestamp: datetime
    payload: dict[str, Any]


class MetadataPublication(BaseModel):
    """Metadata publication schema."""
    trace_id: str
    source_identifier: str
    reference_key: str | None
    output_file_name: str | None
    change_type: str
    rerun_flag: bool
    effective_from: datetime | None
    effective_to: datetime | None


class AccessEvent(BaseModel):
    """Access event schema."""
    user_id: int | None
    event_type: str
    timestamp: datetime
    payload: dict[str, Any]


class AuditRunDetail(BaseModel):
    """Audit run detail response schema."""
    run_id: str
    audit_events: list[AuditEvent]
    metadata_publications: list[MetadataPublication]
    access_events: list[AccessEvent]
