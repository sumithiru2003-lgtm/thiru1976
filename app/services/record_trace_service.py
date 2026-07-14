"""
Record trace service for full record processing trace detail.
"""

import json
from typing import Any

from sqlalchemy.orm import Session

from app.domain.models import (
    AuditEvent,
    ExceptionClassification,
    InputRecord,
    LineageMetadata,
    OutputRecord,
    ReferenceLookup,
    RuleEvaluation,
    ThresholdEvaluation,
    ValidationResult,
)


class RecordTraceService:
    """Service for record trace and audit detail queries."""

    def __init__(self, session: Session):
        """
        Initialize record trace service.

        Args:
            session: SQLAlchemy session
        """
        self.session = session

    def get_record_trace(self, trace_id: str) -> dict[str, Any] | None:
        """
        Get full record processing trace.

        Args:
            trace_id: Record trace identifier

        Returns:
            Dictionary with complete record trace or None if not found
        """
        record = self.session.query(InputRecord).filter(InputRecord.trace_id == trace_id).first()
        if not record:
            return None

        # Validation
        validation = self.session.query(ValidationResult).filter(ValidationResult.trace_id == trace_id).first()
        validation_data = {
            "is_valid": bool(validation.is_valid) if validation else False,
            "failures": [validation.failure_detail] if validation and validation.failure_detail else []
        }

        # Enrichment
        reference = self.session.query(ReferenceLookup).filter(ReferenceLookup.trace_id == trace_id).first()
        enrichment_data = {
            "reference_key": reference.reference_key if reference else None,
            "enrichment_status": reference.lookup_status if reference else "not_attempted",
            "mapped_attributes": {},
            "derived_attributes": {}
        }

        # Rules
        rules = (
            self.session.query(RuleEvaluation)
            .filter(RuleEvaluation.trace_id == trace_id)
            .order_by(RuleEvaluation.execution_order)
            .all()
        )
        rules_data = [
            {
                "rule_id": rule.rule_id,
                "outcome": rule.outcome,
                "evidence": rule.evidence_text
            }
            for rule in rules
        ]

        # Thresholds
        thresholds = (
            self.session.query(ThresholdEvaluation)
            .filter(ThresholdEvaluation.trace_id == trace_id)
            .all()
        )
        thresholds_data = [
            {
                "threshold_id": threshold.threshold_id,
                "measured_value": float(threshold.measured_value),
                "state": threshold.state
            }
            for threshold in thresholds
        ]

        # Disposition
        exception = (
            self.session.query(ExceptionClassification)
            .filter(ExceptionClassification.trace_id == trace_id)
            .first()
        )
        output = self.session.query(OutputRecord).filter(OutputRecord.trace_id == trace_id).first()

        if output and output.output_generated:
            disposition_state = "auto_complete"
            exclusion_reason = None
            output_generated = True
        elif exception:
            disposition_state = exception.disposition
            exclusion_reason = exception.reason_message
            output_generated = False
        else:
            disposition_state = "processing"
            exclusion_reason = None
            output_generated = False

        disposition_data = {
            "state": disposition_state,
            "exclusion_reason": exclusion_reason,
            "output_generated": output_generated
        }

        # Lineage
        lineage = self.session.query(LineageMetadata).filter(LineageMetadata.trace_id == trace_id).first()
        lineage_data = {
            "source_identifier": lineage.source_identifier if lineage else record.source_key,
            "output_file_name": lineage.output_file_name if lineage else None,
            "change_type": lineage.change_type if lineage else "new",
            "rerun_flag": bool(lineage.rerun_flag) if lineage else False
        }

        # Source record
        source_data = {
            "raw_137_record": record.raw_137_record,
            "source_attributes": {"source_key": record.source_key}
        }

        return {
            "trace_id": trace_id,
            "run_id": record.run_id,
            "source_record": source_data,
            "validation": validation_data,
            "enrichment": enrichment_data,
            "rules": rules_data,
            "thresholds": thresholds_data,
            "disposition": disposition_data,
            "lineage": lineage_data
        }

    def get_audit_detail(self, run_id: str) -> dict[str, Any]:
        """
        Get audit and metadata publication detail for a run.

        Args:
            run_id: Run identifier

        Returns:
            Dictionary with audit_events, metadata_publications, access_events
        """
        # Stage and processing audit events
        audit_events = (
            self.session.query(AuditEvent)
            .filter(AuditEvent.run_id == run_id)
            .filter(AuditEvent.event_type.in_(["STAGE_ENTERED", "STAGE_COMPLETED", "PROCESSING_EVENT"]))
            .order_by(AuditEvent.created_at)
            .all()
        )

        audit_events_data = [
            {
                "event_type": event.event_type,
                "stage_name": event.stage_name,
                "trace_id": event.trace_id,
                "timestamp": event.created_at,
                "payload": json.loads(event.payload_json) if event.payload_json else {}
            }
            for event in audit_events
        ]

        # Metadata publications (lineage)
        lineage_records = (
            self.session.query(LineageMetadata)
            .filter(LineageMetadata.run_id == run_id)
            .order_by(LineageMetadata.created_at)
            .all()
        )

        metadata_publications = [
            {
                "trace_id": lineage.trace_id,
                "source_identifier": lineage.source_identifier,
                "reference_key": lineage.reference_key,
                "output_file_name": lineage.output_file_name,
                "change_type": lineage.change_type,
                "rerun_flag": bool(lineage.rerun_flag),
                "effective_from": lineage.effective_from,
                "effective_to": lineage.effective_to
            }
            for lineage in lineage_records
        ]

        # Access events
        access_events = (
            self.session.query(AuditEvent)
            .filter(AuditEvent.run_id == run_id)
            .filter(AuditEvent.event_type == "ACCESS_EVENT")
            .order_by(AuditEvent.created_at)
            .all()
        )

        access_events_data = [
            {
                "user_id": event.user_id,
                "event_type": event.event_type,
                "timestamp": event.created_at,
                "payload": json.loads(event.payload_json) if event.payload_json else {}
            }
            for event in access_events
        ]

        return {
            "run_id": run_id,
            "audit_events": audit_events_data,
            "metadata_publications": metadata_publications,
            "access_events": access_events_data
        }
