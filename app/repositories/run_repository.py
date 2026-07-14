"""Repository for processing runs and run stages."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.domain.models import ProcessingRun, RunStage
from app.repositories.base import BaseRepository


class RunRepository(BaseRepository[ProcessingRun]):
    """Repository for processing run operations."""

    def __init__(self, session: Session):
        """Initialize run repository.

        Args:
            session: Database session
        """
        super().__init__(ProcessingRun, session)
        self.stage_repo = RunStageRepository(session)

    def create_run(
        self,
        run_id: str,
        source_identifier: str,
        input_file_path: str,
        status: str = "received",
        rerun_of_run_id: str | None = None,
    ) -> ProcessingRun:
        """Create a new processing run.

        Args:
            run_id: Unique run identifier
            source_identifier: Source system identifier
            input_file_path: Path to input file
            status: Initial run status
            rerun_of_run_id: Parent run ID if this is a rerun

        Returns:
            Created ProcessingRun instance
        """
        now = datetime.utcnow().isoformat()
        return self.create(
            run_id=run_id,
            source_identifier=source_identifier,
            input_file_path=input_file_path,
            status=status,
            rerun_of_run_id=rerun_of_run_id,
            received_at=now,
        )

    def get_run(self, run_id: str) -> ProcessingRun | None:
        """Get a processing run by ID.

        Args:
            run_id: Run identifier

        Returns:
            ProcessingRun instance or None
        """
        return self.get(run_id=run_id)

    def update_run_status(self, run_id: str, status: str, completed_at: str | None = None) -> ProcessingRun:
        """Update run status and optionally mark as completed.

        Args:
            run_id: Run identifier
            status: New status
            completed_at: Completion timestamp

        Returns:
            Updated ProcessingRun instance
        """
        run = self.get_run(run_id)
        if not run:
            raise ValueError(f"Run not found: {run_id}")

        update_data = {"status": status}
        if completed_at:
            update_data["completed_at"] = completed_at

        return self.update(run, **update_data)

    def update_run_metrics(self, run_id: str, **metrics) -> ProcessingRun:
        """Update run metrics (counts, totals).

        Args:
            run_id: Run identifier
            **metrics: Metric field values to update

        Returns:
            Updated ProcessingRun instance
        """
        run = self.get_run(run_id)
        if not run:
            raise ValueError(f"Run not found: {run_id}")

        return self.update(run, **metrics)

    def list_runs(
        self,
        status: str | None = None,
        limit: int = 20,
        offset: int = 0,
        order_by: str = "-received_at",
    ) -> list[ProcessingRun]:
        """List processing runs with optional filtering and pagination.

        Args:
            status: Filter by status
            limit: Maximum number of runs to return
            offset: Number of runs to skip
            order_by: Field to order by

        Returns:
            List of ProcessingRun instances
        """
        filters = {"status": status} if status else None
        return self.list(filters=filters, limit=limit, offset=offset, order_by=order_by)

    def create_stage(
        self,
        run_id: str,
        stage_id: str,
        stage_name: str,
        status: str = "in_progress",
    ) -> RunStage:
        """Create a new run stage entry.

        Args:
            run_id: Run identifier
            stage_id: Unique stage identifier
            stage_name: Stage name
            status: Initial stage status

        Returns:
            Created RunStage instance
        """
        return self.stage_repo.create_stage(
            stage_id=stage_id,
            run_id=run_id,
            stage_name=stage_name,
            status=status,
        )

    def update_stage(
        self,
        stage_id: str,
        status: str,
        completed_at: str | None = None,
        error_reason: str | None = None,
    ) -> RunStage:
        """Update run stage status and completion.

        Args:
            stage_id: Stage identifier
            status: New status
            completed_at: Completion timestamp
            error_reason: Error reason if failed

        Returns:
            Updated RunStage instance
        """
        return self.stage_repo.update_stage(
            stage_id=stage_id,
            status=status,
            completed_at=completed_at,
            error_reason=error_reason,
        )

    def get_stages(self, run_id: str) -> list[RunStage]:
        """Get all stages for a run.

        Args:
            run_id: Run identifier

        Returns:
            List of RunStage instances
        """
        return self.stage_repo.list(filters={"run_id": run_id}, order_by="entered_at")


class RunStageRepository(BaseRepository[RunStage]):
    """Repository for run stage operations."""

    def __init__(self, session: Session):
        """Initialize run stage repository.

        Args:
            session: Database session
        """
        super().__init__(RunStage, session)

    def create_stage(
        self,
        stage_id: str,
        run_id: str,
        stage_name: str,
        status: str,
    ) -> RunStage:
        """Create a new run stage.

        Args:
            stage_id: Unique stage identifier
            run_id: Run identifier
            stage_name: Stage name
            status: Initial status

        Returns:
            Created RunStage instance
        """
        now = datetime.utcnow().isoformat()
        return self.create(
            id=stage_id,
            run_id=run_id,
            stage_name=stage_name,
            status=status,
            entered_at=now,
        )

    def update_stage(
        self,
        stage_id: str,
        status: str,
        completed_at: str | None = None,
        error_reason: str | None = None,
    ) -> RunStage:
        """Update stage status and completion.

        Args:
            stage_id: Stage identifier
            status: New status
            completed_at: Completion timestamp
            error_reason: Error reason if failed

        Returns:
            Updated RunStage instance
        """
        stage = self.get(id=stage_id)
        if not stage:
            raise ValueError(f"Stage not found: {stage_id}")

        update_data = {"status": status}
        if completed_at:
            update_data["completed_at"] = completed_at
        if error_reason:
            update_data["error_reason"] = error_reason

        return self.update(stage, **update_data)
