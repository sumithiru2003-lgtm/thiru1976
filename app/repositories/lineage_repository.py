"""Repository for lineage metadata."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.domain.models import LineageMetadata
from app.repositories.base import BaseRepository


class LineageRepository(BaseRepository[LineageMetadata]):
    """Repository for lineage metadata operations."""

    def __init__(self, session: Session):
        """Initialize lineage repository.

        Args:
            session: Database session
        """
        super().__init__(LineageMetadata, session)

    def create_lineage(
        self,
        lineage_id: str,
        trace_id: str,
        run_id: str,
        source_identifier: str,
        change_type: str,
        rerun_flag: bool = False,
        reference_key: str | None = None,
        output_file_name: str | None = None,
        effective_from: str | None = None,
        effective_to: str | None = None,
        prior_state_hash: str | None = None,
        current_state_hash: str | None = None,
    ) -> LineageMetadata:
        """Create a new lineage metadata entry.

        Args:
            lineage_id: Unique lineage identifier
            trace_id: Trace identifier
            run_id: Run identifier
            source_identifier: Source system identifier
            change_type: Change type (new, updated, rerun_no_material_change)
            rerun_flag: Whether this is a rerun
            reference_key: Reference key
            output_file_name: Output file name
            effective_from: Effective from timestamp
            effective_to: Effective to timestamp
            prior_state_hash: Prior state hash
            current_state_hash: Current state hash

        Returns:
            Created LineageMetadata instance
        """
        now = datetime.utcnow().isoformat()
        return self.create(
            id=lineage_id,
            trace_id=trace_id,
            run_id=run_id,
            source_identifier=source_identifier,
            reference_key=reference_key,
            output_file_name=output_file_name,
            change_type=change_type,
            rerun_flag=1 if rerun_flag else 0,
            effective_from=effective_from,
            effective_to=effective_to,
            prior_state_hash=prior_state_hash,
            current_state_hash=current_state_hash,
            created_at=now,
        )

    def get_lineage(self, lineage_id: str) -> LineageMetadata | None:
        """Get a lineage metadata entry by ID.

        Args:
            lineage_id: Lineage identifier

        Returns:
            LineageMetadata instance or None
        """
        return self.get(id=lineage_id)

    def list_lineage(
        self,
        run_id: str | None = None,
        trace_id: str | None = None,
        change_type: str | None = None,
        rerun_flag: bool | None = None,
        limit: int = 100,
        offset: int = 0,
        order_by: str = "-created_at",
    ) -> list[LineageMetadata]:
        """List lineage metadata with optional filtering.

        Args:
            run_id: Filter by run ID
            trace_id: Filter by trace ID
            change_type: Filter by change type
            rerun_flag: Filter by rerun flag
            limit: Maximum number of entries to return
            offset: Number of entries to skip
            order_by: Field to order by

        Returns:
            List of LineageMetadata instances
        """
        filters = {}
        if run_id:
            filters["run_id"] = run_id
        if trace_id:
            filters["trace_id"] = trace_id
        if change_type:
            filters["change_type"] = change_type
        if rerun_flag is not None:
            filters["rerun_flag"] = 1 if rerun_flag else 0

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
    ) -> list[LineageMetadata]:
        """List all lineage metadata for a run.

        Args:
            run_id: Run identifier
            limit: Maximum number of entries to return
            offset: Number of entries to skip

        Returns:
            List of LineageMetadata instances
        """
        return self.list_lineage(run_id=run_id, limit=limit, offset=offset)

    def list_by_trace(
        self,
        trace_id: str,
        limit: int = 100,
        offset: int = 0,
    ) -> list[LineageMetadata]:
        """List all lineage metadata for a trace.

        Args:
            trace_id: Trace identifier
            limit: Maximum number of entries to return
            offset: Number of entries to skip

        Returns:
            List of LineageMetadata instances
        """
        return self.list_lineage(trace_id=trace_id, limit=limit, offset=offset)

    def get_trace_lineage(self, trace_id: str) -> LineageMetadata | None:
        """Get the most recent lineage metadata for a trace.

        Args:
            trace_id: Trace identifier

        Returns:
            LineageMetadata instance or None
        """
        results = self.list_lineage(trace_id=trace_id, limit=1, order_by="-created_at")
        return results[0] if results else None

    def batch_insert(self, lineages: list[dict]) -> int:
        """Batch insert lineage metadata entries.

        Args:
            lineages: List of lineage dictionaries

        Returns:
            Number of lineages inserted
        """
        return super().batch_insert(lineages)
