"""Timestamp validation rules (TS-01 through TS-03)."""

from datetime import datetime
from typing import Any


class TimestampRule:
    """Base class for timestamp validation rules."""

    def __init__(self, rule_id: str, execution_order: int):
        self.rule_id = rule_id
        self.execution_order = execution_order

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        """
        Evaluate the timestamp rule against an enriched record.
        
        Args:
            enriched_record: Dict containing source_attributes, reference_attributes,
                           mapped_attributes, derived_attributes
        
        Returns:
            Dict with rule_id, execution_order, outcome, evidence_text
        """
        raise NotImplementedError("Subclasses must implement evaluate()")


class TS01Rule(TimestampRule):
    """TS-01: Validate created timestamp presence and format."""

    def __init__(self):
        super().__init__("TS-01", 17)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        source_attrs = enriched_record.get("source_attributes", {})
        created_ts = source_attrs.get("created_timestamp")

        if not created_ts:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": "Created timestamp is missing"
            }

        try:
            if isinstance(created_ts, str):
                datetime.fromisoformat(created_ts.replace('Z', '+00:00'))
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "pass",
                "evidence_text": f"Created timestamp valid: {created_ts}"
            }
        except (ValueError, AttributeError):
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": f"Created timestamp format invalid: {created_ts}"
            }


class TS02Rule(TimestampRule):
    """TS-02: Validate modified timestamp consistency."""

    def __init__(self):
        super().__init__("TS-02", 18)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        source_attrs = enriched_record.get("source_attributes", {})
        created_ts = source_attrs.get("created_timestamp")
        modified_ts = source_attrs.get("modified_timestamp")

        if not modified_ts:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "pass",
                "evidence_text": "Modified timestamp not present, assuming no modification"
            }

        try:
            if isinstance(created_ts, str):
                created_dt = datetime.fromisoformat(created_ts.replace('Z', '+00:00'))
            else:
                created_dt = None

            if isinstance(modified_ts, str):
                modified_dt = datetime.fromisoformat(modified_ts.replace('Z', '+00:00'))
            else:
                return {
                    "rule_id": self.rule_id,
                    "execution_order": self.execution_order,
                    "outcome": "fail",
                    "evidence_text": f"Modified timestamp format invalid: {modified_ts}"
                }

            if created_dt and modified_dt < created_dt:
                return {
                    "rule_id": self.rule_id,
                    "execution_order": self.execution_order,
                    "outcome": "fail",
                    "evidence_text": f"Modified timestamp {modified_ts} precedes created timestamp {created_ts}"
                }

            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "pass",
                "evidence_text": f"Modified timestamp consistent: {modified_ts}"
            }
        except (ValueError, AttributeError):
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": "Timestamp format error in created or modified timestamp"
            }


class TS03Rule(TimestampRule):
    """TS-03: Validate reference timestamp freshness."""

    def __init__(self):
        super().__init__("TS-03", 19)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        reference_attrs = enriched_record.get("reference_attributes", {})
        ref_timestamp = reference_attrs.get("reference_timestamp")

        if not ref_timestamp:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "inconclusive",
                "evidence_text": "Reference timestamp not available"
            }

        try:
            if isinstance(ref_timestamp, str):
                ref_dt = datetime.fromisoformat(ref_timestamp.replace('Z', '+00:00'))
            else:
                return {
                    "rule_id": self.rule_id,
                    "execution_order": self.execution_order,
                    "outcome": "fail",
                    "evidence_text": f"Reference timestamp format invalid: {ref_timestamp}"
                }

            now = datetime.now(ref_dt.tzinfo) if ref_dt.tzinfo else datetime.now()
            age_days = (now - ref_dt).days

            if age_days > 365:
                return {
                    "rule_id": self.rule_id,
                    "execution_order": self.execution_order,
                    "outcome": "fail",
                    "evidence_text": f"Reference data stale: {age_days} days old"
                }

            if age_days > 90:
                return {
                    "rule_id": self.rule_id,
                    "execution_order": self.execution_order,
                    "outcome": "inconclusive",
                    "evidence_text": f"Reference data aging: {age_days} days old"
                }

            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "pass",
                "evidence_text": f"Reference timestamp fresh: {age_days} days old"
            }
        except (ValueError, AttributeError, TypeError):
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": "Reference timestamp evaluation error"
            }


# Registry of all TS rules
TS_RULES = [
    TS01Rule(),
    TS02Rule(),
    TS03Rule(),
]
