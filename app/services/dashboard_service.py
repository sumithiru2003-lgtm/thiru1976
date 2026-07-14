"""
Dashboard service for aggregated metrics and run list queries.
"""

from typing import Any

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.domain.enums import RunStatus
from app.domain.models import ProcessingRun


class DashboardService:
    """Service for dashboard metrics and run list queries."""

    def __init__(self, session: Session):
        """
        Initialize dashboard service.

        Args:
            session: SQLAlchemy session
        """
        self.session = session

    def get_metrics(self) -> dict[str, Any]:
        """
        Get aggregated dashboard metrics.

        Returns:
            Dictionary with total_runs, active_runs, total_exceptions, success_rate
        """
        total_runs = self.session.query(func.count(ProcessingRun.run_id)).scalar() or 0

        active_runs = (
            self.session.query(func.count(ProcessingRun.run_id))
            .filter(ProcessingRun.status.in_([RunStatus.RECEIVED.value, RunStatus.VALIDATING.value,
                                               RunStatus.ENRICHING.value, RunStatus.EVALUATING.value,
                                               RunStatus.CLASSIFYING.value, RunStatus.PUBLISHING.value]))
            .scalar() or 0
        )

        total_exceptions = (
            self.session.query(func.sum(ProcessingRun.exception_count)).scalar() or 0
        )

        completed_runs = (
            self.session.query(func.count(ProcessingRun.run_id))
            .filter(ProcessingRun.status == RunStatus.COMPLETED.value)
            .scalar() or 0
        )

        success_rate = (completed_runs / total_runs * 100) if total_runs > 0 else 0.0

        return {
            "total_runs": total_runs,
            "active_runs": active_runs,
            "total_exceptions": int(total_exceptions),
            "success_rate": round(success_rate, 2)
        }

    def list_runs(
        self,
        page: int = 1,
        page_size: int = 20,
        status: str = None
    ) -> dict[str, Any]:
        """
        Get paginated list of runs with optional status filtering.

        Args:
            page: Page number (1-indexed)
            page_size: Number of items per page
            status: Optional status filter

        Returns:
            Dictionary with items, total, page, page_size
        """
        query = self.session.query(ProcessingRun)

        if status:
            query = query.filter(ProcessingRun.status == status)

        total = query.count()

        offset = (page - 1) * page_size
        runs = query.order_by(ProcessingRun.received_at.desc()).offset(offset).limit(page_size).all()

        items = [
            {
                "run_id": run.run_id,
                "status": run.status,
                "source_identifier": run.source_identifier,
                "received_count": run.received_count,
                "valid_count": run.valid_count,
                "exception_count": run.exception_count,
                "created_at": run.received_at,
            }
            for run in runs
        ]

        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size
        }
