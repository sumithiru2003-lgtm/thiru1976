"""Repository for audit events."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.domain.models import AuditEvent
from app.repositories.base import BaseRepository


class AuditRepository(BaseRepository[AuditEvent]):
    """Repository for audit event operations."""

    def __init__(self, session: Session):
        """Initialize audit repository.

        Args:
            session: Database session
        """
        super().__init__(AuditEvent, session)

    def create_event(
        self,
        event_id: str,
        run_id: str,
        event_type: str,
        payload_json: str,
        trace_id: str | None = None,
        user_id: str | None = None,
        stage_name: str | None = None,
    ) -> AuditEvent:
        """Create a new audit event.

        Args:
            event_id: Unique event identifier
            run_id: Run identifier
            event_type: Event type
            payload_json: Event payload as JSON string
            trace_id: Trace identifier (optional)
            user_id: User identifier (optional)
            stage_name: Stage name (optional)

        Returns:
            Created AuditEvent instance
        """
        now = datetime.utcnow().isoformat()
        return self.create(
            id=event_id,
            run_id=run_id,
            trace_id=trace_id,
            user_id=user_id,
            event_type=event_type,
            stage_name=stage_name,
            payload_json=payload_json,
            created_at=now,
        )

    def get_event(self, event_id: str) -> AuditEvent | None:
        """Get an audit event by ID.

        Args:
            event_id: Event identifier

        Returns:
            AuditEvent instance or None
        """
        return self.get(id=event_id)

    def list_events(
        self,
        run_id: str | None = None,
        trace_id: str | None = None,
        event_type: str | None = None,
        user_id: str | None = None,
        stage_name: str | None = None,
        limit: int = 100,
        offset: int = 0,
        order_by: str = "-created_at",
    ) -> list[AuditEvent]:
        """List audit events with optional filtering.

        Args:
            run_id: Filter by run ID
            trace_id: Filter by trace ID
            event_type: Filter by event type
            user_id: Filter by user ID
            stage_name: Filter by stage name
            limit: Maximum number of events to return
            offset: Number of events to skip
            order_by: Field to order by

        Returns:
            List of AuditEvent instances
        """
        filters = {}
        if run_id:
            filters["run_id"] = run_id
        if trace_id:
            filters["trace_id"] = trace_id
        if event_type:
            filters["event_type"] = event_type
        if user_id:
            filters["user_id"] = user_id
        if stage_name:
            filters["stage_name"] = stage_name

        return self.list(
            filters=filters if filters else None,
            limit=limit,
            offset=offset,
            order_by=order_by,
        )

    def list_by_run(
        self,
        run_id: str,
        limit: int = 100,
        offset: int = 0,
    ) -> list[AuditEvent]:
        """List all audit events for a run.

        Args:
            run_id: Run identifier
            limit: Maximum number of events to return
            offset: Number of events to skip

        Returns:
            List of AuditEvent instances
        """
        return self.list_events(run_id=run_id, limit=limit, offset=offset)

    def list_by_trace(
        self,
        trace_id: str,
        limit: int = 100,
        offset: int = 0,
    ) -> list[AuditEvent]:
        """List all audit events for a trace.

        Args:
            trace_id: Trace identifier
            limit: Maximum number of events to return
            offset: Number of events to skip

        Returns:
            List of AuditEvent instances
        """
        return self.list_events(trace_id=trace_id, limit=limit, offset=offset)

    def list_access_events(
        self,
        user_id: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[AuditEvent]:
        """List access audit events.

        Args:
            user_id: Filter by user ID
            limit: Maximum number of events to return
            offset: Number of events to skip

        Returns:
            List of AuditEvent instances
        """
        return self.list_events(
            event_type="access",
            user_id=user_id,
            limit=limit,
            offset=offset,
        )

    def batch_insert(self, events: list[dict]) -> int:
        """Batch insert audit events.

        Args:
            events: List of event dictionaries

        Returns:
            Number of events inserted
        """
        return super().batch_insert(events)
