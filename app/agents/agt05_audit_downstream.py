"""AGT-05: Audit and Downstream Agent.

Responsible for publishing audit events, creating lineage metadata with SCD Type 2 support,
and ensuring 100% trace identifier coverage with immutable-style audit logging.
"""

from sqlalchemy.orm import Session

from app.domain.contracts import AuditEnvelope, LineageEnvelope, RecordProcessingContext
from app.repositories.audit_repository import AuditRepository
from app.repositories.lineage_repository import LineageRepository
from app.tools.mcp_t07_audit_lineage import AuditLineageTool
from app.tools.mcp_t09_metadata_publication import MetadataPublicationTool


class AGT05AuditDownstreamAgent:
    """
    AGT-05 Audit and Downstream Agent.

    Role: Audit Logging and Lineage Metadata Publication Specialist
    Goal: Publish immutable audit events and SCD Type 2 lineage metadata
    Backstory: You are a compliance and audit specialist with 18 years of experience
               in SOX-aligned traceability systems. You ensure 100% trace identifier
               coverage, publish immutable audit events for every stage transition,
               and create complete lineage metadata for downstream warehouse consumers.

    Interface:
        - publish_audit(context: RecordProcessingContext) -> list[AuditEnvelope]
        - publish_metadata(context: RecordProcessingContext) -> LineageEnvelope
    """

    def __init__(
        self,
        session: Session,
        audit_tool: AuditLineageTool | None = None,
        metadata_tool: MetadataPublicationTool | None = None,
        audit_repo: AuditRepository | None = None,
        lineage_repo: LineageRepository | None = None,
    ):
        """
        Initialize AGT-05 with audit and metadata tools and repository dependencies.

        Args:
            session: Database session for record persistence
            audit_tool: MCP-T07 Audit and lineage tool
            metadata_tool: MCP-T09 Metadata publication tool
            audit_repo: Audit repository for database access
            lineage_repo: Lineage repository for database access
        """
        self.session = session
        self.audit_tool = audit_tool or AuditLineageTool()
        self.metadata_tool = metadata_tool or MetadataPublicationTool()
        self.audit_repo = audit_repo or AuditRepository(session)
        self.lineage_repo = lineage_repo or LineageRepository(session)

    def publish_audit(self, context: RecordProcessingContext) -> list[AuditEnvelope]:
        """
        Publish audit events for complete record processing context.

        Args:
            context: RecordProcessingContext with full processing history

        Returns:
            List of AuditEnvelope objects published
        """
        audit_events = []

        # Step 1: Create stage completion audit events
        if context.validation_result:
            validation_event = self.audit_tool.create_stage_event(
                event_type="validation_completed",
                run_id=context.run_id,
                trace_id=context.trace_id,
                stage_name="validating",
                payload={
                    "is_valid": context.validation_result.is_valid,
                    "failure_code": context.validation_result.failure_code,
                    "failure_detail": context.validation_result.failure_detail,
                },
            )
            audit_events.append(validation_event)

        if context.enrichment_result:
            enrichment_event = self.audit_tool.create_stage_event(
                event_type="enrichment_completed",
                run_id=context.run_id,
                trace_id=context.trace_id,
                stage_name="enriching",
                payload={
                    "enrichment_status": context.enrichment_result.enrichment_status,
                    "reference_key": context.enrichment_result.reference_attributes.get("reference_key"),
                },
            )
            audit_events.append(enrichment_event)

        if context.rule_decision:
            rule_event = self.audit_tool.create_stage_event(
                event_type="rule_evaluation_completed",
                run_id=context.run_id,
                trace_id=context.trace_id,
                stage_name="evaluating",
                payload={
                    "disposition": context.rule_decision.disposition,
                    "rule_count": len(context.rule_decision.rule_outcomes),
                    "threshold_count": len(context.rule_decision.threshold_outcomes),
                },
            )
            audit_events.append(rule_event)

        if context.disposition_result:
            disposition_event = self.audit_tool.create_stage_event(
                event_type="disposition_classified",
                run_id=context.run_id,
                trace_id=context.trace_id,
                stage_name="classifying",
                payload={
                    "disposition": context.disposition_result.disposition,
                    "category": context.disposition_result.category,
                    "reason_code": context.disposition_result.reason_code,
                    "exclusion_reason": context.disposition_result.exclusion_reason,
                },
            )
            audit_events.append(disposition_event)

        # Step 2: Persist audit events
        for event in audit_events:
            self.audit_repo.create_event(
                event_type=event.event_type,
                run_id=event.run_id,
                trace_id=event.trace_id,
                user_id=event.user_id,
                stage_name=event.stage_name,
                payload=event.payload,
            )

        return audit_events

    def publish_metadata(self, context: RecordProcessingContext) -> LineageEnvelope:
        """
        Publish lineage metadata with SCD Type 2 support.

        Args:
            context: RecordProcessingContext with full processing history

        Returns:
            LineageEnvelope with complete lineage metadata
        """
        # Step 1: Build lineage envelope
        lineage = self.metadata_tool.create_lineage_record(
            trace_id=context.trace_id,
            run_id=context.run_id,
            source_identifier=context.run_id,  # Source file identifier
            reference_key=context.enrichment_result.reference_attributes.get("reference_key")
            if context.enrichment_result
            else None,
            output_file_name=f"{context.run_id}_output.dat"
            if context.output_record and context.output_record.output_generated
            else None,
        )

        # Step 2: Persist lineage metadata
        self.lineage_repo.create_lineage(
            trace_id=lineage.trace_id,
            run_id=lineage.run_id,
            source_identifier=lineage.source_identifier,
            reference_key=lineage.reference_key,
            output_file_name=lineage.output_file_name,
            change_type=lineage.change_type,
            rerun_flag=lineage.rerun_flag,
            effective_from=lineage.effective_from,
            effective_to=lineage.effective_to,
            prior_state_hash=lineage.prior_state_hash,
            current_state_hash=lineage.current_state_hash,
        )

        return lineage
