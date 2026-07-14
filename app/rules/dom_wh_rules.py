"""Domain warehouse validation rule (DOM-WH-01)."""

from typing import Any


class DomainWarehouseRule:
    """Base class for domain warehouse validation rules."""

    def __init__(self, rule_id: str, execution_order: int):
        self.rule_id = rule_id
        self.execution_order = execution_order

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        """
        Evaluate the domain warehouse rule against an enriched record.
        
        Args:
            enriched_record: Dict containing source_attributes, reference_attributes,
                           mapped_attributes, derived_attributes
        
        Returns:
            Dict with rule_id, execution_order, outcome, evidence_text
        """
        raise NotImplementedError("Subclasses must implement evaluate()")


class DOMWH01Rule(DomainWarehouseRule):
    """DOM-WH-01: Validate domain warehouse readiness and compatibility."""

    def __init__(self):
        super().__init__("DOM-WH-01", 22)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        mapped_attrs = enriched_record.get("mapped_attributes", {})
        derived_attrs = enriched_record.get("derived_attributes", {})

        warehouse_required_fields = {
            "customer_id",
            "order_id",
            "product_code",
            "quantity",
            "unit_price",
            "status_code"
        }

        present_fields = set(mapped_attrs.keys())
        missing_fields = warehouse_required_fields - present_fields

        if missing_fields:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": f"Warehouse-required fields missing: {', '.join(missing_fields)}"
            }

        has_metadata = bool(derived_attrs.get("warehouse_metadata"))
        has_lineage = bool(derived_attrs.get("lineage_id"))

        if not has_metadata:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "inconclusive",
                "evidence_text": "Warehouse metadata not yet generated"
            }

        if not has_lineage:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "inconclusive",
                "evidence_text": "Lineage ID not yet assigned"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": "Record ready for domain warehouse publication"
        }


# Registry of all DOM-WH rules
DOM_WH_RULES = [
    DOMWH01Rule(),
]
