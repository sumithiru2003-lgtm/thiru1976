"""AGT-03: Rules and Threshold Agent.

Responsible for executing all 22 rules in deterministic order (EX, MAP, TS, DEF, DOM-WH),
evaluating TH-01 and TH-02 thresholds, and building the complete RuleDecisionSnapshot.
"""

from sqlalchemy.orm import Session

from app.domain.contracts import EnrichedRecord, RuleDecisionSnapshot, RuleOutcome, ThresholdOutcome
from app.repositories.record_repository import RecordRepository
from app.tools.mcp_t04_rules_mapping import RulesMappingTool
from app.tools.mcp_t05_threshold_scoring import ThresholdScoringTool


class AGT03RulesThresholdAgent:
    """
    AGT-03 Rules and Threshold Agent.

    Role: Business Rules Validation and Threshold Evaluation Specialist
    Goal: Execute all rules in deterministic order and evaluate thresholds
    Backstory: You are a business rules analyst with 15 years of experience in
               deterministic decision engines. You execute rules in strict order,
               evaluate thresholds with precision, and classify every record into
               exactly one disposition: auto-complete, review-required, or blocked.

    Interface:
        - evaluate_record(record: EnrichedRecord) -> RuleDecisionSnapshot
    """

    def __init__(
        self,
        session: Session,
        rules_tool: RulesMappingTool | None = None,
        threshold_tool: ThresholdScoringTool | None = None,
        record_repo: RecordRepository | None = None,
    ):
        """
        Initialize AGT-03 with rules and threshold tools and repository dependencies.

        Args:
            session: Database session for record persistence
            rules_tool: MCP-T04 Rules mapping tool
            threshold_tool: MCP-T05 Threshold scoring tool
            record_repo: Record repository for database access
        """
        self.session = session
        self.rules_tool = rules_tool or RulesMappingTool()
        self.threshold_tool = threshold_tool or ThresholdScoringTool()
        self.record_repo = record_repo or RecordRepository(session)

    def evaluate_record(self, record: EnrichedRecord) -> RuleDecisionSnapshot:
        """
        Evaluate enriched record through all rules and thresholds.

        Args:
            record: EnrichedRecord with source, reference, mapped, and derived attributes

        Returns:
            RuleDecisionSnapshot with complete rule outcomes, threshold outcomes, and disposition
        """
        # Step 1: Execute all rules in deterministic order
        rule_results = self.rules_tool.execute_rules(record)

        # Step 2: Persist rule evaluation results
        for rule_outcome in rule_results.outcomes:
            self.record_repo.create_rule_evaluation(
                trace_id=record.trace_id,
                run_id=record.run_id,
                rule_id=rule_outcome.rule_id,
                execution_order=rule_outcome.execution_order,
                outcome=rule_outcome.outcome,
                evidence_text=rule_outcome.evidence_text,
            )

        # Step 3: Evaluate thresholds TH-01 and TH-02
        threshold_outcomes = self.threshold_tool.evaluate_thresholds(rule_results)

        # Step 4: Persist threshold evaluation results
        for threshold_outcome in threshold_outcomes.outcomes:
            self.record_repo.create_threshold_evaluation(
                trace_id=record.trace_id,
                run_id=record.run_id,
                threshold_id=threshold_outcome.threshold_id,
                measured_value=threshold_outcome.measured_value,
                state=threshold_outcome.state,
                evidence_text=threshold_outcome.evidence_text,
            )

        # Step 5: Determine disposition based on rules and thresholds
        disposition = self._determine_disposition(
            rule_results.outcomes,
            threshold_outcomes.outcomes,
        )

        # Step 6: Build complete rule decision snapshot
        snapshot = RuleDecisionSnapshot(
            trace_id=record.trace_id,
            rule_outcomes=[
                RuleOutcome(
                    rule_id=r.rule_id,
                    execution_order=r.execution_order,
                    outcome=r.outcome,
                    evidence_text=r.evidence_text,
                )
                for r in rule_results.outcomes
            ],
            threshold_outcomes=[
                ThresholdOutcome(
                    threshold_id=t.threshold_id,
                    measured_value=t.measured_value,
                    state=t.state,
                    evidence_text=t.evidence_text,
                )
                for t in threshold_outcomes.outcomes
            ],
            disposition=disposition,
        )

        return snapshot

    def _determine_disposition(
        self,
        rule_outcomes: list,
        threshold_outcomes: list,
    ) -> str:
        """
        Determine disposition based on rule and threshold outcomes.

        Logic:
            - blocked: Any rule fails OR TH-01 fails
            - review_required: TH-01/TH-02 trigger review OR any rule is inconclusive
            - auto_complete: All rules pass AND all thresholds pass

        Args:
            rule_outcomes: List of rule outcome objects
            threshold_outcomes: List of threshold outcome objects

        Returns:
            Disposition string: "auto_complete", "review_required", or "blocked"
        """
        # Check for rule failures
        has_failed_rule = any(r.outcome == "fail" for r in rule_outcomes)
        has_inconclusive_rule = any(r.outcome == "inconclusive" for r in rule_outcomes)

        # Check for threshold failures
        has_failed_threshold = any(t.state == "fail" for t in threshold_outcomes)
        has_review_threshold = any(t.state == "review" for t in threshold_outcomes)

        # Disposition logic
        if has_failed_rule or has_failed_threshold:
            return "blocked"
        elif has_inconclusive_rule or has_review_threshold:
            return "review_required"
        else:
            return "auto_complete"
