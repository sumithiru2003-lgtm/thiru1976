"""Rerun manager for approved reprocessing with lineage linkage.

Manages rerun logic including lineage tracking, state change detection,
and rerun_flag propagation for downstream warehouse consumers.
"""

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.domain.enums import ChangeType
from app.orchestration.run_coordinator import RunCoordinator
from app.repositories.lineage_repository import LineageRepository
from app.repositories.run_repository import RunRepository


class RerunManager:
    """
    Rerun manager for approved reprocessing with lineage linkage.

    Responsibilities:
        - Initiate approved reruns with lineage tracking
        - Detect material state changes between runs
        - Set rerun_flag and change_type for downstream consumers
        - Link reruns to original runs via prior_state_hash
    """

    def __init__(
        self,
        session: Session,
        run_coordinator: RunCoordinator | None = None,
        run_repo: RunRepository | None = None,
        lineage_repo: LineageRepository | None = None,
    ):
        """
        Initialize rerun manager with database session and dependencies.

        Args:
            session: Database session for all operations
            run_coordinator: Run coordinator for executing reruns
            run_repo: Run repository for database access
            lineage_repo: Lineage repository for database access
        """
        self.session = session
        self.run_coordinator = run_coordinator or RunCoordinator(session)
        self.run_repo = run_repo or RunRepository(session)
        self.lineage_repo = lineage_repo or LineageRepository(session)

    def initiate_rerun(
        self,
        original_run_id: str,
        file_path: str,
        reason: str,
    ) -> str:
        """
        Initiate an approved rerun for a previous processing run.

        Args:
            original_run_id: Original run identifier
            file_path: Path to input file (may be same or different from original)
            reason: Reason for rerun (e.g., "reference_data_update", "rule_correction")

        Returns:
            rerun_id: New run identifier for the rerun

        Raises:
            ValueError: If original run not found or is not rerunnable
        """
        # Step 1: Validate original run exists
        original_run = self.run_repo.get_run(original_run_id)
        if not original_run:
            raise ValueError(f"Original run {original_run_id} not found")

        # Step 2: Execute rerun via coordinator
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        rerun_source_identifier = f"RERUN-{original_run_id}-{timestamp}"

        rerun_id = self.run_coordinator.execute_run(
            file_path=file_path,
            source_identifier=rerun_source_identifier,
        )

        # Step 3: Update lineage records to link rerun to original
        self._link_rerun_lineage(original_run_id, rerun_id, reason)

        return rerun_id

    def _link_rerun_lineage(
        self,
        original_run_id: str,
        rerun_id: str,
        reason: str,
    ) -> None:
        """
        Link rerun lineage records to original run records.

        Args:
            original_run_id: Original run identifier
            rerun_id: Rerun identifier
            reason: Reason for rerun
        """
        # Step 1: Get original lineage records
        original_lineage_records = self.lineage_repo.list_by_run(original_run_id)

        # Step 2: Get rerun lineage records
        rerun_lineage_records = self.lineage_repo.list_by_run(rerun_id)

        # Step 3: Match records by trace_id suffix and detect material changes
        for rerun_lineage in rerun_lineage_records:
            # Find corresponding original lineage by trace_id pattern
            # Original: RUN-20260714120000-000001
            # Rerun:    RUN-20260714120100-000001
            # Match by sequence_number
            rerun_trace_suffix = rerun_lineage.trace_id.split("-")[-1]

            original_lineage = None
            for orig in original_lineage_records:
                orig_trace_suffix = orig.trace_id.split("-")[-1]
                if orig_trace_suffix == rerun_trace_suffix:
                    original_lineage = orig
                    break

            if original_lineage:
                # Detect material change
                has_material_change = self._detect_material_change(
                    original_lineage.current_state_hash,
                    rerun_lineage.current_state_hash,
                )

                # Update rerun lineage with linkage
                change_type = (
                    ChangeType.UPDATED.value
                    if has_material_change
                    else ChangeType.RERUN_NO_MATERIAL_CHANGE.value
                )

                self.lineage_repo.update(
                    rerun_lineage.id,
                    {
                        "rerun_flag": True,
                        "change_type": change_type,
                        "prior_state_hash": original_lineage.current_state_hash,
                    },
                )

    def _detect_material_change(
        self,
        original_state_hash: str | None,
        rerun_state_hash: str | None,
    ) -> bool:
        """
        Detect if there is a material change between original and rerun state.

        Args:
            original_state_hash: Original state hash
            rerun_state_hash: Rerun state hash

        Returns:
            True if material change detected, False otherwise
        """
        if original_state_hash is None or rerun_state_hash is None:
            return True  # Assume material change if either hash missing

        return original_state_hash != rerun_state_hash

    def get_rerun_lineage(self, trace_id: str) -> list:
        """
        Get complete rerun lineage for a trace_id.

        Args:
            trace_id: Trace identifier

        Returns:
            List of lineage records ordered by effective_from
        """
        return self.lineage_repo.get_trace_lineage(trace_id)

    def list_reruns_for_run(self, original_run_id: str) -> list:
        """
        List all reruns for a given original run.

        Args:
            original_run_id: Original run identifier

        Returns:
            List of rerun identifiers
        """
        # Query lineage records with rerun_flag=True linked to original run
        lineage_records = self.lineage_repo.list_by_run(original_run_id)
        rerun_ids = set()

        for lineage in lineage_records:
            if lineage.rerun_flag:
                rerun_ids.add(lineage.run_id)

        return sorted(rerun_ids)
