"""Repository for exception classifications."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.domain.models import ExceptionClassification
from app.repositories.base import BaseRepository


class ExceptionRepository(BaseRepository[ExceptionClassification]):
    """Repository for exception classification operations."""

    def __init__(self, session: Session):
        """Initialize exception repository.

        Args:
            session: Database session
        """
        super().__init__(ExceptionClassification, session)

    def create_exception(
        self,
        exception_id: str,
        trace_id: str,
        category: str,
        disposition: str,
        reason_code: str,
        reason_message: str,
    ) -> ExceptionClassification:
        """Create a new exception classification.

        Args:
            exception_id: Unique exception identifier
            trace_id: Trace identifier
            category: Exception category
            disposition: Disposition (review_required or blocked)
            reason_code: Reason code
            reason_message: Reason message

        Returns:
            Created ExceptionClassification instance
        """
        now = datetime.utcnow().isoformat()
        return self.create(
            id=exception_id,
            trace_id=trace_id,
            category=category,
            disposition=disposition,
            reason_code=reason_code,
            reason_message=reason_message,
            created_at=now,
        )

    def get_exception(self, exception_id: str) -> ExceptionClassification | None:
        """Get an exception classification by ID.

        Args:
            exception_id: Exception identifier

        Returns:
            ExceptionClassification instance or None
        """
        return self.get(id=exception_id)

    def get_by_trace(self, trace_id: str) -> ExceptionClassification | None:
        """Get exception classification by trace ID.

        Args:
            trace_id: Trace identifier

        Returns:
            ExceptionClassification instance or None
        """
        return self.get(trace_id=trace_id)

    def list_exceptions(
        self,
        disposition: str | None = None,
        category: str | None = None,
        limit: int = 100,
        offset: int = 0,
        order_by: str = "-created_at",
    ) -> list[ExceptionClassification]:
        """List exception classifications with optional filtering.

        Args:
            disposition: Filter by disposition
            category: Filter by category
            limit: Maximum number of exceptions to return
            offset: Number of exceptions to skip
            order_by: Field to order by

        Returns:
            List of ExceptionClassification instances
        """
        filters = {}
        if disposition:
            filters["disposition"] = disposition
        if category:
            filters["category"] = category

        return self.list(
            filters=filters if filters else None,
            limit=limit,
            offset=offset,
            order_by=order_by,
        )

    def list_review_required(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[ExceptionClassification]:
        """List review-required exceptions.

        Args:
            limit: Maximum number of exceptions to return
            offset: Number of exceptions to skip

        Returns:
            List of ExceptionClassification instances
        """
        return self.list_exceptions(disposition="review_required", limit=limit, offset=offset)

    def list_blocked(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[ExceptionClassification]:
        """List blocked exceptions.

        Args:
            limit: Maximum number of exceptions to return
            offset: Number of exceptions to skip

        Returns:
            List of ExceptionClassification instances
        """
        return self.list_exceptions(disposition="blocked", limit=limit, offset=offset)

    def count_by_disposition(self, disposition: str) -> int:
        """Count exceptions by disposition.

        Args:
            disposition: Disposition to count

        Returns:
            Count of exceptions
        """
        return self.count(filters={"disposition": disposition})

    def count_by_category(self, category: str) -> int:
        """Count exceptions by category.

        Args:
            category: Category to count

        Returns:
            Count of exceptions
        """
        return self.count(filters={"category": category})

    def batch_insert(self, exceptions: list[dict]) -> int:
        """Batch insert exception classifications.

        Args:
            exceptions: List of exception dictionaries

        Returns:
            Number of exceptions inserted
        """
        return super().batch_insert(exceptions)
