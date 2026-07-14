"""Run coordinator for end-to-end run lifecycle orchestration.

Orchestrates the five-agent workflow from intake through audit publication,
managing stage transitions and exception handling.
"""

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.agents.agt01_intake_validation import AGT01IntakeValidationAgent
from app.agents.agt02_reference_enrichment import AGT02ReferenceEnrichmentAgent
from app.agents.agt03_rules_thresholds import AGT03RulesThresholdAgent
from app.agents.agt04_output_exception import AGT04OutputExceptionAgent
from app.agents.agt05_audit_downstream import AGT05AuditDownstreamAgent
from app.domain.contracts import RecordProcessingContext
from app.domain.enums import RunStatus, StageStatus
from app.domain.errors import RunCoordinationError
from app.orchestration.stage_machine import StageMachine
from app.repositories.run_repository import RunRepository, RunStageRepository


class RunCoordinator:
    """
    Run coordinator for end-to-end run lifecycle orchestration.

    Responsibilities:
        - Create new processing runs
        - Orchestrate AGT-01 through AGT-05 in sequence
        - Manage stage transitions via StageMachine
        - Track run metrics (received, valid, exception counts)
        - Handle failures and error states
    """

    def __init__(
        self,
        session: Session,
        stage_machine: StageMachine | None = None,
        run_repo: RunRepository | None = None,
        stage_repo: RunStageRepository | None = None,
    ):
        """
        Initialize run coordinator with database session and dependencies.

        Args:
            session: Database session for all operations
            stage_machine: Stage machine for transition validation
            run_repo: Run repository for database access
            stage_repo: Stage repository for database access
        """
        self.session = session
        self.stage_machine = stage_machine or StageMachine()
        self.run_repo = run_repo or RunRepository(session)
        self.stage_repo = stage_repo or RunStageRepository(session)

        # Initialize agents
        self.agt01 = AGT01IntakeValidationAgent(session)
        self.agt02 = AGT02ReferenceEnrichmentAgent(session)
        self.agt03 = AGT03RulesThresholdAgent(session)
        self.agt04 = AGT04OutputExceptionAgent(session)
        self.agt05 = AGT05AuditDownstreamAgent(session)

    def execute_run(self, file_path: str, source_identifier: str) -> str:
        """
        Execute complete processing run from intake through audit publication.

        Args:
            file_path: Path to 137-byte input file
            source_identifier: Source identifier for the run

        Returns:
            run_id: Processing run identifier

        Raises:
            RunCoordinationError: If run execution fails
        """
        # Step 1: Create processing run
        run_id = self._create_run(source_identifier, file_path)

        try:
            # Step 2: Execute AGT-01 Intake Validation
            self._transition_to_stage(run_id, RunStatus.VALIDATING.value)
            input_records = self.agt01.ingest_file(run_id, file_path)
            self._complete_stage(run_id, "validating")

            # Calculate validation metrics
            valid_count = sum(1 for r in input_records if r.source_attributes)
            exception_count = len(input_records) - valid_count

            # Update run metrics
            self.run_repo.update_run_metrics(
                run_id=run_id,
                received_count=len(input_records),
                valid_count=valid_count,
                exception_count=exception_count,
            )

            # Step 3: Execute AGT-02 through AGT-05 for each record
            self._transition_to_stage(run_id, RunStatus.ENRICHING.value)

            for input_record in input_records:
                # Skip invalid records
                if not input_record.source_attributes:
                    continue

                try:
                    # AGT-02: Reference Enrichment
                    enriched_record = self.agt02.enrich_record(input_record)

                    # AGT-03: Rules and Thresholds
                    rule_decision = self.agt03.evaluate_record(enriched_record)

                    # AGT-04: Output and Exception
                    disposition_result = self.agt04.classify_disposition(rule_decision)
                    output_record = self.agt04.build_output_record(rule_decision)

                    # AGT-05: Audit and Downstream
                    context = RecordProcessingContext(
                        trace_id=input_record.trace_id,
                        run_id=run_id,
                        sequence_number=input_record.sequence_number,
                        raw_137_record=input_record.raw_record,
                        source_attributes=input_record.source_attributes,
                        enrichment_result=enriched_record,
                        rule_decision=rule_decision,
                        disposition_result=disposition_result,
                        output_record=output_record,
                    )
                    self.agt05.publish_audit(context)
                    self.agt05.publish_metadata(context)

                except Exception as e:
                    # Record-level error: log and continue with next record
                    print(f"Error processing record {input_record.trace_id}: {e}")
                    exception_count += 1

            # Step 4: Complete remaining stages
            self._complete_stage(run_id, "enriching")
            self._transition_to_stage(run_id, RunStatus.EVALUATING.value)
            self._complete_stage(run_id, "evaluating")
            self._transition_to_stage(run_id, RunStatus.CLASSIFYING.value)
            self._complete_stage(run_id, "classifying")
            self._transition_to_stage(run_id, RunStatus.PUBLISHING.value)
            self._complete_stage(run_id, "publishing")

            # Step 5: Mark run as completed
            self._transition_to_stage(run_id, RunStatus.COMPLETED.value)

            return run_id

        except Exception as e:
            # Run-level error: mark run as failed
            self._transition_to_stage(run_id, RunStatus.FAILED.value)
            raise RunCoordinationError(f"Run {run_id} failed: {e}")

    def _create_run(self, source_identifier: str, input_file_path: str) -> str:
        """
        Create a new processing run.

        Args:
            source_identifier: Source identifier for the run
            input_file_path: Path to input file

        Returns:
            run_id: Processing run identifier
        """
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        run_id = f"RUN-{timestamp}"

        self.run_repo.create_run(
            run_id=run_id,
            source_identifier=source_identifier,
            input_file_path=input_file_path,
            status=RunStatus.RECEIVED.value,
        )

        # Create initial stage
        self._create_stage(run_id, "received", StageStatus.COMPLETED.value)

        return run_id

    def _transition_to_stage(self, run_id: str, new_status: str) -> None:
        """
        Transition run to a new status.

        Args:
            run_id: Processing run identifier
            new_status: Target run status
        """
        run = self.run_repo.get_run(run_id)
        if not run:
            raise RunCoordinationError(f"Run {run_id} not found")

        # Validate transition
        self.stage_machine.validate_transition(run.status, new_status)

        # Update run status
        self.run_repo.update_run_status(run_id, new_status)

    def _create_stage(self, run_id: str, stage_name: str, status: str) -> None:
        """
        Create a new stage record.

        Args:
            run_id: Processing run identifier
            stage_name: Stage name
            status: Stage status
        """
        stage_id = f"{run_id}-{stage_name}"
        self.stage_repo.create_stage(
            stage_id=stage_id,
            run_id=run_id,
            stage_name=stage_name,
            status=status,
        )

    def _complete_stage(self, run_id: str, stage_name: str) -> None:
        """
        Mark a stage as completed.

        Args:
            run_id: Processing run identifier
            stage_name: Stage name
        """
        stage_id = f"{run_id}-{stage_name}"
        self.stage_repo.update_stage(
            stage_id=stage_id,
            status=StageStatus.COMPLETED.value,
            completed_at=datetime.now(timezone.utc).isoformat(),
        )

    def get_run_status(self, run_id: str) -> dict:
        """
        Get current run status and metrics.

        Args:
            run_id: Processing run identifier

        Returns:
            Dictionary with run status and metrics
        """
        run = self.run_repo.get_run(run_id)
        if not run:
            raise RunCoordinationError(f"Run {run_id} not found")

        return {
            "run_id": run.run_id,
            "source_identifier": run.source_identifier,
            "status": run.status,
            "received_count": run.received_count,
            "valid_count": run.valid_count,
            "exception_count": run.exception_count,
            "received_at": run.received_at,
            "completed_at": run.completed_at,
        }
