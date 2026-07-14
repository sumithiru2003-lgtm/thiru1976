"""AGT-04: Output and Exception Agent.

Responsible for classifying disposition, creating exception classifications for
review-required and blocked records, and building 187-byte output records for
auto-complete records only.
"""

from sqlalchemy.orm import Session

from app.domain.contracts import DispositionResult, Output187Record, RuleDecisionSnapshot
from app.repositories.exception_repository import ExceptionRepository
from app.repositories.record_repository import RecordRepository
from app.tools.mcp_t06_exception_routing import ExceptionRoutingTool
from app.tools.mcp_t08_output_packaging import OutputPackagingTool


class AGT04OutputExceptionAgent:
    """
    AGT-04 Output and Exception Agent.

    Role: Disposition Classification and Output Generation Specialist
    Goal: Classify every record into auto-complete, review-required, or blocked
    Backstory: You are an output specialist with 10 years of experience in
               deterministic record classification. You generate 187-byte output
               records only for auto-complete records, create explicit exception
               classifications for non-output records, and ensure 0% unexplained
               exception outcomes.

    Interface:
        - classify_disposition(snapshot: RuleDecisionSnapshot) -> DispositionResult
        - build_output_record(snapshot: RuleDecisionSnapshot) -> Output187Record | None
    """

    def __init__(
        self,
        session: Session,
        exception_tool: ExceptionRoutingTool | None = None,
        output_tool: OutputPackagingTool | None = None,
        record_repo: RecordRepository | None = None,
        exception_repo: ExceptionRepository | None = None,
    ):
        """
        Initialize AGT-04 with exception and output tools and repository dependencies.

        Args:
            session: Database session for record persistence
            exception_tool: MCP-T06 Exception routing tool
            output_tool: MCP-T08 Output packaging tool
            record_repo: Record repository for database access
            exception_repo: Exception repository for database access
        """
        self.session = session
        self.exception_tool = exception_tool or ExceptionRoutingTool()
        self.output_tool = output_tool or OutputPackagingTool()
        self.record_repo = record_repo or RecordRepository(session)
        self.exception_repo = exception_repo or ExceptionRepository(session)

    def classify_disposition(self, snapshot: RuleDecisionSnapshot) -> DispositionResult:
        """
        Classify disposition and create exception if necessary.

        Args:
            snapshot: RuleDecisionSnapshot with complete rule and threshold evaluation

        Returns:
            DispositionResult with classification details
        """
        # Step 1: Determine if this is an exception case
        if snapshot.disposition in ["review_required", "blocked"]:
            # Create exception classification
            exception_classification = self.exception_tool.create_exception(snapshot)

            # Persist exception classification
            self.exception_repo.create_exception(
                trace_id=snapshot.trace_id,
                run_id=exception_classification.run_id,
                disposition=exception_classification.disposition,
                category=exception_classification.category,
                reason_code=exception_classification.reason_code,
                reason_message=exception_classification.reason_message,
                exclusion_reason=exception_classification.exclusion_reason,
            )

            return DispositionResult(
                trace_id=snapshot.trace_id,
                disposition=snapshot.disposition,
                category=exception_classification.category,
                reason_code=exception_classification.reason_code,
                reason_message=exception_classification.reason_message,
                exclusion_reason=exception_classification.exclusion_reason,
            )
        else:
            # Auto-complete: no exception
            return DispositionResult(
                trace_id=snapshot.trace_id,
                disposition="auto_complete",
            )

    def build_output_record(self, snapshot: RuleDecisionSnapshot) -> Output187Record | None:
        """
        Build 187-byte output record for auto-complete records only.

        Args:
            snapshot: RuleDecisionSnapshot with disposition

        Returns:
            Output187Record if auto-complete, None otherwise
        """
        # Step 1: Check if record is eligible for output
        if not snapshot.is_output_eligible():
            # Not eligible: return None (no output generated)
            return Output187Record(
                trace_id=snapshot.trace_id,
                formatted_record="",
                output_generated=False,
                exclusion_reason=f"DISPOSITION_{snapshot.disposition.upper()}",
            )

        # Step 2: Format 187-byte output record
        try:
            formatted_record = self.output_tool.format_187_record(snapshot)

            # Step 3: Persist output record
            self.record_repo.create_output(
                trace_id=snapshot.trace_id,
                run_id=snapshot.trace_id.split("-")[0],  # Extract run_id from trace_id
                formatted_187_record=formatted_record,
                output_generated=True,
            )

            return Output187Record(
                trace_id=snapshot.trace_id,
                formatted_record=formatted_record,
                output_generated=True,
            )
        except Exception as e:
            # Output formatting failed
            self.record_repo.create_output(
                trace_id=snapshot.trace_id,
                run_id=snapshot.trace_id.split("-")[0],
                formatted_187_record="",
                output_generated=False,
            )

            return Output187Record(
                trace_id=snapshot.trace_id,
                formatted_record="",
                output_generated=False,
                exclusion_reason=f"OUTPUT_FORMATTING_ERROR: {str(e)}",
            )
