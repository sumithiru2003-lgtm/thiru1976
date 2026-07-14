"""MCP-T05: Threshold scoring tool."""

from typing import Any

from app.rules.thresholds import ThresholdEvaluator
from app.tools.mcp_t04_rules_mapping import OrderedRuleResults


class ThresholdOutcomeMap:
    """Map of threshold evaluations."""

    def __init__(self, threshold_outcomes: list[dict[str, Any]]):
        self.threshold_outcomes = threshold_outcomes
        self._outcomes_by_id = {
            t["threshold_id"]: t for t in threshold_outcomes
        }

    def get_threshold(self, threshold_id: str) -> dict[str, Any]:
        """Get specific threshold outcome by ID."""
        return self._outcomes_by_id.get(threshold_id)

    def has_failure(self) -> bool:
        """Check if any threshold failed."""
        return any(t["state"] == "fail" for t in self.threshold_outcomes)

    def has_review(self) -> bool:
        """Check if any threshold triggered review."""
        return any(t["state"] == "review" for t in self.threshold_outcomes)

    def all_passed(self) -> bool:
        """Check if all thresholds passed."""
        return all(t["state"] == "pass" for t in self.threshold_outcomes)


class ThresholdScoringTool:
    """
    MCP-T05: Threshold scoring for TH-01 and TH-02.
    
    Responsibilities:
    - Evaluate TH-01 (exclusion percentage > 25%)
    - Evaluate TH-02 (UNKNOWN percentage > 10%)
    - Determine disposition recommendation
    """

    def __init__(self):
        self.evaluator = ThresholdEvaluator()

    def evaluate_thresholds(
        self,
        snapshot: OrderedRuleResults,
        threshold_ids: list[str] = None
    ) -> ThresholdOutcomeMap:
        """
        Evaluate thresholds based on rule outcomes.
        
        Args:
            snapshot: Ordered rule results from MCP-T04
            threshold_ids: Optional list of specific threshold IDs.
                         If None, evaluates TH-01 and TH-02.
        
        Returns:
            ThresholdOutcomeMap with evaluation results
        """
        rule_outcomes = snapshot.rule_outcomes

        if threshold_ids is None:
            threshold_ids = ["TH-01", "TH-02"]

        outcomes = []

        for threshold_id in threshold_ids:
            if threshold_id == "TH-01":
                outcome = self.evaluator.evaluate_th01(rule_outcomes)
                outcomes.append(outcome)
            elif threshold_id == "TH-02":
                outcome = self.evaluator.evaluate_th02(rule_outcomes)
                outcomes.append(outcome)

        return ThresholdOutcomeMap(outcomes)

    def determine_disposition(
        self,
        rule_outcomes: list[dict[str, Any]],
        threshold_outcomes: list[dict[str, Any]]
    ) -> str:
        """
        Determine record disposition based on rules and thresholds.
        
        Args:
            rule_outcomes: List of rule evaluation results
            threshold_outcomes: List of threshold evaluation results
        
        Returns:
            Disposition: "auto_complete", "review_required", or "blocked"
        """
        return self.evaluator.determine_disposition(rule_outcomes, threshold_outcomes)

    def get_threshold_configs(self) -> dict[str, dict[str, Any]]:
        """
        Get threshold configuration details.
        
        Returns:
            Dict of threshold configurations
        """
        return self.evaluator.threshold_configs
