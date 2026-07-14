"""Threshold evaluators (TH-01 and TH-02)."""

from datetime import datetime
from typing import Any


class ThresholdEvaluator:
    """Evaluates threshold conditions TH-01 and TH-02."""

    def __init__(self):
        self.threshold_configs = {
            "TH-01": {
                "threshold_id": "TH-01",
                "description": "Exclusion percentage threshold",
                "limit": 0.25,  # 25%
                "operator": "greater_than"
            },
            "TH-02": {
                "threshold_id": "TH-02",
                "description": "UNKNOWN percentage threshold",
                "limit": 0.10,  # 10%
                "operator": "greater_than"
            }
        }

    def evaluate_th01(self, rule_outcomes: list[dict[str, Any]]) -> dict[str, Any]:
        """
        Evaluate TH-01: Exclusion percentage > 25%.
        
        Args:
            rule_outcomes: List of rule evaluation results
        
        Returns:
            Dict with threshold_id, measured_value, state, evidence_text
        """
        total_rules = len(rule_outcomes)
        if total_rules == 0:
            return {
                "threshold_id": "TH-01",
                "measured_value": 0.0,
                "state": "pass",
                "evidence_text": "No rules executed, threshold not applicable",
                "evaluated_at": datetime.utcnow().isoformat()
            }

        fail_count = sum(1 for r in rule_outcomes if r.get("outcome") == "fail")
        exclusion_percentage = fail_count / total_rules

        limit = self.threshold_configs["TH-01"]["limit"]

        if exclusion_percentage > limit:
            state = "fail"
            evidence_text = f"Exclusion percentage {exclusion_percentage:.2%} exceeds threshold {limit:.2%} ({fail_count}/{total_rules} rules failed)"
        elif exclusion_percentage == limit:
            state = "review"
            evidence_text = f"Exclusion percentage {exclusion_percentage:.2%} equals threshold {limit:.2%} ({fail_count}/{total_rules} rules failed)"
        else:
            state = "pass"
            evidence_text = f"Exclusion percentage {exclusion_percentage:.2%} within threshold {limit:.2%} ({fail_count}/{total_rules} rules failed)"

        return {
            "threshold_id": "TH-01",
            "measured_value": exclusion_percentage,
            "state": state,
            "evidence_text": evidence_text,
            "evaluated_at": datetime.utcnow().isoformat()
        }

    def evaluate_th02(self, rule_outcomes: list[dict[str, Any]]) -> dict[str, Any]:
        """
        Evaluate TH-02: UNKNOWN percentage > 10%.
        
        Args:
            rule_outcomes: List of rule evaluation results
        
        Returns:
            Dict with threshold_id, measured_value, state, evidence_text
        """
        total_rules = len(rule_outcomes)
        if total_rules == 0:
            return {
                "threshold_id": "TH-02",
                "measured_value": 0.0,
                "state": "pass",
                "evidence_text": "No rules executed, threshold not applicable",
                "evaluated_at": datetime.utcnow().isoformat()
            }

        inconclusive_count = sum(1 for r in rule_outcomes if r.get("outcome") == "inconclusive")
        unknown_percentage = inconclusive_count / total_rules

        limit = self.threshold_configs["TH-02"]["limit"]

        if unknown_percentage > limit:
            state = "review"
            evidence_text = f"UNKNOWN percentage {unknown_percentage:.2%} exceeds threshold {limit:.2%} ({inconclusive_count}/{total_rules} rules inconclusive)"
        elif unknown_percentage == limit:
            state = "review"
            evidence_text = f"UNKNOWN percentage {unknown_percentage:.2%} equals threshold {limit:.2%} ({inconclusive_count}/{total_rules} rules inconclusive)"
        else:
            state = "pass"
            evidence_text = f"UNKNOWN percentage {unknown_percentage:.2%} within threshold {limit:.2%} ({inconclusive_count}/{total_rules} rules inconclusive)"

        return {
            "threshold_id": "TH-02",
            "measured_value": unknown_percentage,
            "state": state,
            "evidence_text": evidence_text,
            "evaluated_at": datetime.utcnow().isoformat()
        }

    def evaluate_all(self, rule_outcomes: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """
        Evaluate both TH-01 and TH-02 thresholds.
        
        Args:
            rule_outcomes: List of rule evaluation results
        
        Returns:
            List of threshold evaluation results
        """
        return [
            self.evaluate_th01(rule_outcomes),
            self.evaluate_th02(rule_outcomes)
        ]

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
        has_fail = any(r.get("outcome") == "fail" for r in rule_outcomes)

        th01_state = next((t["state"] for t in threshold_outcomes if t["threshold_id"] == "TH-01"), "pass")
        th02_state = next((t["state"] for t in threshold_outcomes if t["threshold_id"] == "TH-02"), "pass")

        if th01_state == "fail":
            return "blocked"

        if has_fail:
            return "blocked"

        if th01_state == "review" or th02_state == "review":
            return "review_required"

        has_inconclusive = any(r.get("outcome") == "inconclusive" for r in rule_outcomes)
        if has_inconclusive:
            return "review_required"

        return "auto_complete"
