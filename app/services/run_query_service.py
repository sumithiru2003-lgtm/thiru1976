"""
Run query service for run detail and execution operations.
"""

from typing import Any

from sqlalchemy.orm import Session

from app.domain.models import ProcessingRun, RunStage


class RunQueryService:
    """Service for run detail queries and execution operations."""

    def __init__(self, session: Session):
        """
        Initialize run query service.

        Args:
            session: SQLAlchemy session
        """
        self.session = session

    def get_run_detail(self, run_id: str) -> dict[str, Any] | None:
        """
        Get full run detail with stages and metrics.

        Args:
            run_id: Run identifier

        Returns:
            Dictionary with run detail or None if not found
        """
        run = self.session.query(ProcessingRun).filter(ProcessingRun.run_id == run_id).first()
        if not run:
            return None

        stages = (
            self.session.query(RunStage)
            .filter(RunStage.run_id == run_id)
            .order_by(RunStage.entered_at)
            .all()
        )

        stage_list = [
            {
                "stage_name": stage.stage_name,
                "entered_at": stage.entered_at,
                "completed_at": stage.completed_at,
                "status": stage.status,
            }
            for stage in stages
        ]

        return {
            "run_id": run.run_id,
            "rerun_of_run_id": run.rerun_of_run_id,
            "source_identifier": run.source_identifier,
            "status": run.status,
            "stages": stage_list,
            "metrics": {
                "run_id": run.run_id,
                "status": run.status,
                "received_count": run.received_count,
                "valid_count": run.valid_count,
                "invalid_count": run.invalid_count,
                "enriched_count": run.enriched_count,
                "partial_enrichment_count": run.partial_enrichment_count,
                "exception_count": run.exception_count,
                "output_ready_count": run.output_ready_count,
                "threshold_trigger_total": run.threshold_trigger_total,
                "rule_trigger_total": run.rule_trigger_total,
                "created_at": run.received_at,
            }
        }

    def list_exceptions(
        self,
        page: int = 1,
        page_size: int = 20,
        run_id: str = None,
        disposition: str = None,
        category: str = None
    ) -> dict[str, Any]:
        """
        Get paginated exception queue with filtering.

        Args:
            page: Page number (1-indexed)
            page_size: Number of items per page
            run_id: Optional run_id filter
            disposition: Optional disposition filter (review_required, blocked)
            category: Optional category filter

        Returns:
            Dictionary with items, total, page, page_size
        """
        from app.domain.models import ExceptionClassification, InputRecord

        query = (
            self.session.query(ExceptionClassification, InputRecord)
            .join(InputRecord, ExceptionClassification.trace_id == InputRecord.trace_id)
        )

        if run_id:
            query = query.filter(InputRecord.run_id == run_id)
        if disposition:
            query = query.filter(ExceptionClassification.disposition == disposition)
        if category:
            query = query.filter(ExceptionClassification.category == category)

        total = query.count()

        offset = (page - 1) * page_size
        results = query.order_by(ExceptionClassification.created_at.desc()).offset(offset).limit(page_size).all()

        items = [
            {
                "trace_id": exc.trace_id,
                "run_id": record.run_id,
                "category": exc.category,
                "disposition": exc.disposition,
                "reason_code": exc.reason_code,
                "reason_message": exc.reason_message,
            }
            for exc, record in results
        ]

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size
        }
