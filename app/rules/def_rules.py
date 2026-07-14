"""Definition validation rules (DEF-01 through DEF-02)."""

from typing import Any


class DefinitionRule:
    """Base class for definition validation rules."""

    def __init__(self, rule_id: str, execution_order: int):
        self.rule_id = rule_id
        self.execution_order = execution_order

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        """
        Evaluate the definition rule against an enriched record.
        
        Args:
            enriched_record: Dict containing source_attributes, reference_attributes,
                           mapped_attributes, derived_attributes
        
        Returns:
            Dict with rule_id, execution_order, outcome, evidence_text
        """
        raise NotImplementedError("Subclasses must implement evaluate()")


class DEF01Rule(DefinitionRule):
    """DEF-01: Validate record definition completeness."""

    def __init__(self):
        super().__init__("DEF-01", 20)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        source_attrs = enriched_record.get("source_attributes", {})
        mapped_attrs = enriched_record.get("mapped_attributes", {})

        core_fields = {"customer_id", "order_id", "product_code"}
        source_fields = set(source_attrs.keys())
        mapped_fields = set(mapped_attrs.keys())

        missing_in_source = core_fields - source_fields
        missing_in_mapped = core_fields - mapped_fields

        if missing_in_source and missing_in_mapped:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": f"Core fields missing from both source and mapped: {missing_in_source}"
            }

        if missing_in_mapped:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "inconclusive",
                "evidence_text": f"Core fields present in source but not mapped: {missing_in_mapped}"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": "All core definition fields present"
        }


class DEF02Rule(DefinitionRule):
    """DEF-02: Validate reference definition alignment."""

    def __init__(self):
        super().__init__("DEF-02", 21)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        reference_attrs = enriched_record.get("reference_attributes", {})
        mapped_attrs = enriched_record.get("mapped_attributes", {})

        if not reference_attrs:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "inconclusive",
                "evidence_text": "No reference data available for definition alignment check"
            }

        alignment_fields = ["product_code", "customer_id"]
        misalignments = []

        for field in alignment_fields:
            ref_value = reference_attrs.get(field)
            mapped_value = mapped_attrs.get(field)

            if ref_value and mapped_value and str(ref_value) != str(mapped_value):
                misalignments.append(f"{field}: ref={ref_value}, mapped={mapped_value}")

        if misalignments:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": f"Definition misalignment detected: {'; '.join(misalignments)}"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": "Reference definition aligned with mapped attributes"
        }


# Registry of all DEF rules
DEF_RULES = [
    DEF01Rule(),
    DEF02Rule(),
]
