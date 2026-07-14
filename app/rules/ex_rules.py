"""Exception validation rules (EX-01 through EX-08)."""

from typing import Any


class ExceptionRule:
    """Base class for exception validation rules."""

    def __init__(self, rule_id: str, execution_order: int):
        self.rule_id = rule_id
        self.execution_order = execution_order

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        """
        Evaluate the rule against an enriched record.
        
        Args:
            enriched_record: Dict containing source_attributes, reference_attributes,
                           mapped_attributes, derived_attributes
        
        Returns:
            Dict with rule_id, execution_order, outcome, evidence_text
        """
        raise NotImplementedError("Subclasses must implement evaluate()")


class EX01Rule(ExceptionRule):
    """EX-01: Validate exception code field presence and format."""

    def __init__(self):
        super().__init__("EX-01", 1)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        source_attrs = enriched_record.get("source_attributes", {})
        exception_code = source_attrs.get("exception_code")

        if not exception_code:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": "Exception code field is missing or empty"
            }

        if not isinstance(exception_code, str) or len(exception_code.strip()) == 0:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": f"Exception code format invalid: {exception_code}"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": f"Exception code validated: {exception_code}"
        }


class EX02Rule(ExceptionRule):
    """EX-02: Validate exception category classification."""

    def __init__(self):
        super().__init__("EX-02", 2)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        derived_attrs = enriched_record.get("derived_attributes", {})
        exception_category = derived_attrs.get("exception_category")

        valid_categories = {"structural", "reference", "mapping", "rule", "threshold"}

        if not exception_category:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "inconclusive",
                "evidence_text": "Exception category not yet derived"
            }

        if exception_category not in valid_categories:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": f"Invalid exception category: {exception_category}"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": f"Exception category valid: {exception_category}"
        }


class EX03Rule(ExceptionRule):
    """EX-03: Validate exception priority level."""

    def __init__(self):
        super().__init__("EX-03", 3)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        derived_attrs = enriched_record.get("derived_attributes", {})
        priority = derived_attrs.get("priority_level")

        valid_priorities = {"low", "medium", "high", "critical"}

        if not priority:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "pass",
                "evidence_text": "Priority level not set, defaulting to medium"
            }

        if priority not in valid_priorities:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": f"Invalid priority level: {priority}"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": f"Priority level valid: {priority}"
        }


class EX04Rule(ExceptionRule):
    """EX-04: Validate exception status field."""

    def __init__(self):
        super().__init__("EX-04", 4)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        source_attrs = enriched_record.get("source_attributes", {})
        status = source_attrs.get("status")

        valid_statuses = {"active", "resolved", "pending", "escalated"}

        if not status:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": "Exception status field is missing"
            }

        if status not in valid_statuses:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": f"Invalid status value: {status}"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": f"Status valid: {status}"
        }


class EX05Rule(ExceptionRule):
    """EX-05: Validate exception timestamp presence."""

    def __init__(self):
        super().__init__("EX-05", 5)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        source_attrs = enriched_record.get("source_attributes", {})
        timestamp = source_attrs.get("exception_timestamp")

        if not timestamp:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": "Exception timestamp is missing"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": f"Timestamp present: {timestamp}"
        }


class EX06Rule(ExceptionRule):
    """EX-06: Validate exception description field."""

    def __init__(self):
        super().__init__("EX-06", 6)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        source_attrs = enriched_record.get("source_attributes", {})
        description = source_attrs.get("exception_description")

        if not description or len(str(description).strip()) == 0:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": "Exception description is missing or empty"
            }

        if len(str(description)) < 10:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": "Exception description too short (minimum 10 characters)"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": f"Description valid, length: {len(str(description))}"
        }


class EX07Rule(ExceptionRule):
    """EX-07: Validate exception owner assignment."""

    def __init__(self):
        super().__init__("EX-07", 7)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        reference_attrs = enriched_record.get("reference_attributes", {})
        owner = reference_attrs.get("assigned_owner")

        if not owner:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "inconclusive",
                "evidence_text": "Owner assignment not found in reference data"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": f"Owner assigned: {owner}"
        }


class EX08Rule(ExceptionRule):
    """EX-08: Validate exception resolution deadline."""

    def __init__(self):
        super().__init__("EX-08", 8)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        derived_attrs = enriched_record.get("derived_attributes", {})
        deadline = derived_attrs.get("resolution_deadline")

        if not deadline:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "pass",
                "evidence_text": "No deadline specified, defaulting to standard SLA"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": f"Deadline specified: {deadline}"
        }


# Registry of all EX rules
EX_RULES = [
    EX01Rule(),
    EX02Rule(),
    EX03Rule(),
    EX04Rule(),
    EX05Rule(),
    EX06Rule(),
    EX07Rule(),
    EX08Rule(),
]
