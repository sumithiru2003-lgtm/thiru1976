"""Repository for input records and validation/enrichment results."""

from datetime import datetime

from sqlalchemy.orm import Session

from app.domain.models import (
    InputRecord,
    OutputRecord,
    ReferenceLookup,
    RuleEvaluation,
    ThresholdEvaluation,
    ValidationResult,
)
from app.repositories.base import BaseRepository


class RecordRepository(BaseRepository[InputRecord]):
    """Repository for input record operations."""

    def __init__(self, session: Session):
        """Initialize record repository.

        Args:
            session: Database session
        """
        super().__init__(InputRecord, session)

    def create_record(
        self,
        trace_id: str,
        run_id: str,
        sequence_number: int,
        raw_137_record: str,
        source_key: str | None = None,
    ) -> InputRecord:
        """Create a new input record.

        Args:
            trace_id: Unique trace identifier
            run_id: Run identifier
            sequence_number: Record sequence number
            raw_137_record: Raw 137-byte record
            source_key: Source key extracted from record

        Returns:
            Created InputRecord instance
        """
        now = datetime.utcnow().isoformat()
        return self.create(
            trace_id=trace_id,
            run_id=run_id,
            sequence_number=sequence_number,
            raw_137_record=raw_137_record,
            source_key=source_key,
            created_at=now,
        )

    def get_record(self, trace_id: str) -> InputRecord | None:
        """Get an input record by trace ID.

        Args:
            trace_id: Trace identifier

        Returns:
            InputRecord instance or None
        """
        return self.get(trace_id=trace_id)

    def list_records(
        self,
        run_id: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[InputRecord]:
        """List input records with optional filtering.

        Args:
            run_id: Filter by run ID
            limit: Maximum number of records to return
            offset: Number of records to skip

        Returns:
            List of InputRecord instances
        """
        filters = {"run_id": run_id} if run_id else None
        return self.list(filters=filters, limit=limit, offset=offset, order_by="sequence_number")

    def batch_insert_records(self, records: list[dict]) -> int:
        """Batch insert input records.

        Args:
            records: List of record dictionaries

        Returns:
            Number of records inserted
        """
        return self.batch_insert(records)

    def create_validation(
        self,
        validation_id: str,
        trace_id: str,
        is_valid: bool,
        failure_code: str | None = None,
        failure_detail: str | None = None,
    ) -> ValidationResult:
        """Create a validation result.

        Args:
            validation_id: Unique validation identifier
            trace_id: Trace identifier
            is_valid: Validation outcome
            failure_code: Failure code if invalid
            failure_detail: Failure detail if invalid

        Returns:
            Created ValidationResult instance
        """
        now = datetime.utcnow().isoformat()
        validation_repo = BaseRepository(ValidationResult, self.session)
        return validation_repo.create(
            id=validation_id,
            trace_id=trace_id,
            is_valid=1 if is_valid else 0,
            failure_code=failure_code,
            failure_detail=failure_detail,
            validated_at=now,
        )

    def batch_insert_validations(self, validations: list[dict]) -> int:
        """Batch insert validation results.

        Args:
            validations: List of validation dictionaries

        Returns:
            Number of validations inserted
        """
        validation_repo = BaseRepository(ValidationResult, self.session)
        return validation_repo.batch_insert(validations)

    def create_reference_lookup(
        self,
        lookup_id: str,
        trace_id: str,
        reference_key: str | None,
        raw_111_record: str | None,
        lookup_status: str,
        ambiguity_reason: str | None = None,
    ) -> ReferenceLookup:
        """Create a reference lookup result.

        Args:
            lookup_id: Unique lookup identifier
            trace_id: Trace identifier
            reference_key: Reference key
            raw_111_record: Raw 111-byte reference record
            lookup_status: Lookup status (found, missing, invalid, stale, ambiguous)
            ambiguity_reason: Reason if ambiguous

        Returns:
            Created ReferenceLookup instance
        """
        now = datetime.utcnow().isoformat()
        lookup_repo = BaseRepository(ReferenceLookup, self.session)
        return lookup_repo.create(
            id=lookup_id,
            trace_id=trace_id,
            reference_key=reference_key,
            raw_111_record=raw_111_record,
            lookup_status=lookup_status,
            ambiguity_reason=ambiguity_reason,
            looked_up_at=now,
        )

    def batch_insert_lookups(self, lookups: list[dict]) -> int:
        """Batch insert reference lookups.

        Args:
            lookups: List of lookup dictionaries

        Returns:
            Number of lookups inserted
        """
        lookup_repo = BaseRepository(ReferenceLookup, self.session)
        return lookup_repo.batch_insert(lookups)

    def create_rule_evaluation(
        self,
        evaluation_id: str,
        trace_id: str,
        rule_id: str,
        execution_order: int,
        outcome: str,
        evidence_text: str,
    ) -> RuleEvaluation:
        """Create a rule evaluation result.

        Args:
            evaluation_id: Unique evaluation identifier
            trace_id: Trace identifier
            rule_id: Rule identifier
            execution_order: Rule execution order
            outcome: Rule outcome (pass, fail, inconclusive)
            evidence_text: Evidence text

        Returns:
            Created RuleEvaluation instance
        """
        now = datetime.utcnow().isoformat()
        rule_repo = BaseRepository(RuleEvaluation, self.session)
        return rule_repo.create(
            id=evaluation_id,
            trace_id=trace_id,
            rule_id=rule_id,
            execution_order=execution_order,
            outcome=outcome,
            evidence_text=evidence_text,
            evaluated_at=now,
        )

    def batch_insert_rules(self, evaluations: list[dict]) -> int:
        """Batch insert rule evaluations.

        Args:
            evaluations: List of evaluation dictionaries

        Returns:
            Number of evaluations inserted
        """
        rule_repo = BaseRepository(RuleEvaluation, self.session)
        return rule_repo.batch_insert(evaluations)

    def create_threshold_evaluation(
        self,
        evaluation_id: str,
        trace_id: str,
        threshold_id: str,
        measured_value: float,
        state: str,
        evidence_text: str,
    ) -> ThresholdEvaluation:
        """Create a threshold evaluation result.

        Args:
            evaluation_id: Unique evaluation identifier
            trace_id: Trace identifier
            threshold_id: Threshold identifier (TH-01 or TH-02)
            measured_value: Measured value
            state: Threshold state (pass, review, fail)
            evidence_text: Evidence text

        Returns:
            Created ThresholdEvaluation instance
        """
        now = datetime.utcnow().isoformat()
        threshold_repo = BaseRepository(ThresholdEvaluation, self.session)
        return threshold_repo.create(
            id=evaluation_id,
            trace_id=trace_id,
            threshold_id=threshold_id,
            measured_value=measured_value,
            state=state,
            evidence_text=evidence_text,
            evaluated_at=now,
        )

    def batch_insert_thresholds(self, evaluations: list[dict]) -> int:
        """Batch insert threshold evaluations.

        Args:
            evaluations: List of evaluation dictionaries

        Returns:
            Number of evaluations inserted
        """
        threshold_repo = BaseRepository(ThresholdEvaluation, self.session)
        return threshold_repo.batch_insert(evaluations)

    def create_output(
        self,
        output_id: str,
        trace_id: str,
        run_id: str,
        output_generated: bool,
        formatted_187_record: str | None = None,
        output_file_name: str | None = None,
        exclusion_reason: str | None = None,
    ) -> OutputRecord:
        """Create an output record.

        Args:
            output_id: Unique output identifier
            trace_id: Trace identifier
            run_id: Run identifier
            output_generated: Whether output was generated
            formatted_187_record: Formatted 187-byte output record
            output_file_name: Output file name
            exclusion_reason: Exclusion reason if not generated

        Returns:
            Created OutputRecord instance
        """
        now = datetime.utcnow().isoformat()
        output_repo = BaseRepository(OutputRecord, self.session)
        return output_repo.create(
            id=output_id,
            trace_id=trace_id,
            run_id=run_id,
            output_generated=1 if output_generated else 0,
            formatted_187_record=formatted_187_record,
            output_file_name=output_file_name,
            exclusion_reason=exclusion_reason,
            created_at=now,
        )

    def batch_insert_outputs(self, outputs: list[dict]) -> int:
        """Batch insert output records.

        Args:
            outputs: List of output dictionaries

        Returns:
            Number of outputs inserted
        """
        output_repo = BaseRepository(OutputRecord, self.session)
        return output_repo.batch_insert(outputs)
