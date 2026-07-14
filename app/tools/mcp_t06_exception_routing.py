"""MCP-T06: Exception routing tool."""

from datetime import datetime
from typing import Any


class ExceptionClassification:
    """Classification result for exception routing."""

    def __init__(
        self,
        trace_id: str,
        category: str,
        disposition: str,
        reason_code: str,
        reason_message: str,
        threshold_code: str = None,
        rule_code: str = None
    ):
        self.trace_id = trace_id
        self.category = category
        self.disposition = disposition
        self.reason_code = reason_code
        self.reason_message = reason_message
        self.threshold_code = threshold_code
        self.rule_code = rule_code
        self.created_at = datetime.utcnow().isoformat()


class ExceptionRoutingTool:
    """
    MCP-T06: Exception routing and classification.
    
    Responsibilities:
    - Create exception classifications for review-required and blocked records
    - Determine exception category (structural, reference, mapping, rule, threshold)
    - Generate reason codes and messages
    """

    def create_exception(self, snapshot: dict[str, Any]) -> ExceptionClassification:
        """
        Create exception classification from rule decision snapshot.
        
        Args:
            snapshot: Rule decision snapshot with rule_outcomes, threshold_outcomes,
                     disposition, trace_id
        
        Returns:
            ExceptionClassification with routing details
        """
        trace_id = snapshot.get("trace_id", "unknown")
        disposition = snapshot.get("disposition", "blocked")
        rule_outcomes = snapshot.get("rule_outcomes", [])
        threshold_outcomes = snapshot.get("threshold_outcomes", [])

        category, reason_code, reason_message, threshold_code, rule_code = self._determine_exception_details(
            rule_outcomes, threshold_outcomes, disposition
        )

        return ExceptionClassification(
            trace_id=trace_id,
            category=category,
            disposition=disposition,
            reason_code=reason_code,
            reason_message=reason_message,
            threshold_code=threshold_code,
            rule_code=rule_code
        )

    def _determine_exception_details(
        self,
        rule_outcomes: list[dict[str, Any]],
        threshold_outcomes: list[dict[str, Any]],
        disposition: str
    ) -> tuple:
        """
        Determine exception category and reason from outcomes.
        
        Returns:
            Tuple of (category, reason_code, reason_message, threshold_code, rule_code)
        """
        failed_rules = [r for r in rule_outcomes if r.get("outcome") == "fail"]
        inconclusive_rules = [r for r in rule_outcomes if r.get("outcome") == "inconclusive"]
        failed_thresholds = [t for t in threshold_outcomes if t["state"] in ("fail", "review")]

        if failed_thresholds:
            threshold = failed_thresholds[0]
            category = "threshold"
            threshold_code = threshold["threshold_id"]
            reason_code = f"THRESHOLD_{threshold_code.replace('-', '_')}"
            reason_message = threshold["evidence_text"]
            rule_code = None

        elif failed_rules:
            rule = failed_rules[0]
            rule_id = rule["rule_id"]

            if rule_id.startswith("EX-"):
                category = "structural"
            elif rule_id.startswith("MAP-"):
                category = "mapping"
            elif rule_id.startswith("TS-") or rule_id.startswith("DEF-") or rule_id.startswith("DOM-WH-"):
                category = "rule"
            else:
                category = "rule"

            rule_code = rule_id
            reason_code = f"RULE_{rule_id.replace('-', '_')}_FAILED"
            reason_message = rule["evidence_text"]
            threshold_code = None

        elif inconclusive_rules:
            rule = inconclusive_rules[0]
            rule_id = rule["rule_id"]
            category = "reference" if "reference" in rule["evidence_text"].lower() else "rule"
            rule_code = rule_id
            reason_code = f"RULE_{rule_id.replace('-', '_')}_INCONCLUSIVE"
            reason_message = rule["evidence_text"]
            threshold_code = None

        else:
            category = "unknown"
            reason_code = "UNKNOWN_EXCEPTION"
            reason_message = f"Record classified as {disposition} with no explicit failure"
            threshold_code = None
            rule_code = None

        return category, reason_code, reason_message, threshold_code, rule_code

    def categorize_by_disposition(
        self,
        exceptions: list[ExceptionClassification]
    ) -> dict[str, list[ExceptionClassification]]:
        """
        Group exceptions by disposition.
        
        Args:
            exceptions: List of exception classifications
        
        Returns:
            Dict mapping disposition to list of exceptions
        """
        by_disposition = {"review_required": [], "blocked": []}

        for exception in exceptions:
            if exception.disposition in by_disposition:
                by_disposition[exception.disposition].append(exception)

        return by_disposition

    def categorize_by_type(
        self,
        exceptions: list[ExceptionClassification]
    ) -> dict[str, list[ExceptionClassification]]:
        """
        Group exceptions by category.
        
        Args:
            exceptions: List of exception classifications
        
        Returns:
            Dict mapping category to list of exceptions
        """
        by_category = {}

        for exception in exceptions:
            if exception.category not in by_category:
                by_category[exception.category] = []
            by_category[exception.category].append(exception)

        return by_category
