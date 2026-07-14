"""MCP-T07: Audit and lineage logging tool."""

import json
from datetime import datetime
from typing import Any


class AuditEvent:
    """Audit event for stage or access logging."""

    def __init__(
        self,
        event_type: str,
        run_id: str,
        trace_id: str | None = None,
        user_id: str | None = None,
        stage_name: str | None = None,
        payload: dict[str, Any] | None = None
    ):
        self.event_type = event_type
        self.run_id = run_id
        self.trace_id = trace_id
        self.user_id = user_id
        self.stage_name = stage_name
        self.payload = payload or {}
        self.created_at = datetime.utcnow().isoformat()


class AuditLineageTool:
    """
    MCP-T07: Audit and lineage logging.
    
    Responsibilities:
    - Emit stage transition events
    - Emit access audit events
    - Structure audit payloads for persistence
    """

    def __init__(self):
        self.events = []

    def emit_stage_event(self, event: AuditEvent) -> None:
        """
        Emit stage processing event.
        
        Args:
            event: AuditEvent with stage details
        """
        if not event.stage_name:
            raise ValueError("Stage events must have stage_name")

        self.events.append(event)

    def emit_access_event(self, event: AuditEvent) -> None:
        """
        Emit user access event.
        
        Args:
            event: AuditEvent with access details
        """
        if not event.user_id:
            raise ValueError("Access events must have user_id")

        self.events.append(event)

    def create_stage_event(
        self,
        event_type: str,
        run_id: str,
        stage_name: str,
        trace_id: str | None = None,
        payload: dict[str, Any] | None = None
    ) -> AuditEvent:
        """
        Create stage transition event.
        
        Args:
            event_type: Event type (e.g., "STAGE_ENTERED", "STAGE_COMPLETED")
            run_id: Processing run ID
            stage_name: Stage name
            trace_id: Optional record trace ID
            payload: Optional event payload
        
        Returns:
            AuditEvent ready for emission
        """
        return AuditEvent(
            event_type=event_type,
            run_id=run_id,
            trace_id=trace_id,
            stage_name=stage_name,
            payload=payload
        )

    def create_access_event(
        self,
        event_type: str,
        run_id: str,
        user_id: str,
        payload: dict[str, Any] | None = None
    ) -> AuditEvent:
        """
        Create user access event.
        
        Args:
            event_type: Event type (e.g., "EXCEPTION_VIEWED", "AUDIT_VIEWED")
            run_id: Processing run ID
            user_id: User ID
            payload: Optional event payload
        
        Returns:
            AuditEvent ready for emission
        """
        return AuditEvent(
            event_type=event_type,
            run_id=run_id,
            user_id=user_id,
            payload=payload
        )

    def create_record_event(
        self,
        event_type: str,
        run_id: str,
        trace_id: str,
        stage_name: str,
        payload: dict[str, Any] | None = None
    ) -> AuditEvent:
        """
        Create record-level processing event.
        
        Args:
            event_type: Event type (e.g., "RECORD_VALIDATED", "RECORD_ENRICHED")
            run_id: Processing run ID
            trace_id: Record trace ID
            stage_name: Current stage
            payload: Event payload
        
        Returns:
            AuditEvent ready for emission
        """
        return AuditEvent(
            event_type=event_type,
            run_id=run_id,
            trace_id=trace_id,
            stage_name=stage_name,
            payload=payload
        )

    def serialize_event(self, event: AuditEvent) -> dict[str, Any]:
        """
        Serialize audit event for persistence.
        
        Args:
            event: AuditEvent to serialize
        
        Returns:
            Dict ready for database insertion
        """
        return {
            "event_type": event.event_type,
            "run_id": event.run_id,
            "trace_id": event.trace_id,
            "user_id": event.user_id,
            "stage_name": event.stage_name,
            "payload_json": json.dumps(event.payload),
            "created_at": event.created_at
        }

    def get_events(self) -> list:
        """Get all emitted events."""
        return self.events

    def clear_events(self) -> None:
        """Clear event buffer."""
        self.events = []
