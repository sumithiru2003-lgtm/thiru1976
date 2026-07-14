"""Mapping validation rules (MAP-01 through MAP-08)."""

from typing import Any


class MappingRule:
    """Base class for mapping validation rules."""

    def __init__(self, rule_id: str, execution_order: int):
        self.rule_id = rule_id
        self.execution_order = execution_order

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        """
        Evaluate the mapping rule against an enriched record.
        
        Args:
            enriched_record: Dict containing source_attributes, reference_attributes,
                           mapped_attributes, derived_attributes
        
        Returns:
            Dict with rule_id, execution_order, outcome, evidence_text
        """
        raise NotImplementedError("Subclasses must implement evaluate()")


class MAP01Rule(MappingRule):
    """MAP-01: Validate source-to-target field mapping completeness."""

    def __init__(self):
        super().__init__("MAP-01", 9)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        mapped_attrs = enriched_record.get("mapped_attributes", {})

        required_fields = {"customer_id", "order_id", "product_code"}
        missing_fields = required_fields - set(mapped_attrs.keys())

        if missing_fields:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": f"Missing required mapped fields: {', '.join(missing_fields)}"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": "All required fields mapped successfully"
        }


class MAP02Rule(MappingRule):
    """MAP-02: Validate customer ID mapping consistency."""

    def __init__(self):
        super().__init__("MAP-02", 10)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        source_attrs = enriched_record.get("source_attributes", {})
        mapped_attrs = enriched_record.get("mapped_attributes", {})

        source_customer_id = source_attrs.get("customer_id")
        mapped_customer_id = mapped_attrs.get("customer_id")

        if not mapped_customer_id:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": "Customer ID not mapped"
            }

        if source_customer_id and str(source_customer_id) != str(mapped_customer_id):
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": f"Customer ID mismatch: source={source_customer_id}, mapped={mapped_customer_id}"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": f"Customer ID consistent: {mapped_customer_id}"
        }


class MAP03Rule(MappingRule):
    """MAP-03: Validate order ID mapping format."""

    def __init__(self):
        super().__init__("MAP-03", 11)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        mapped_attrs = enriched_record.get("mapped_attributes", {})
        order_id = mapped_attrs.get("order_id")

        if not order_id:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": "Order ID not mapped"
            }

        if not isinstance(order_id, str) or len(order_id) < 5:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": f"Order ID format invalid: {order_id}"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": f"Order ID format valid: {order_id}"
        }


class MAP04Rule(MappingRule):
    """MAP-04: Validate product code mapping."""

    def __init__(self):
        super().__init__("MAP-04", 12)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        mapped_attrs = enriched_record.get("mapped_attributes", {})
        reference_attrs = enriched_record.get("reference_attributes", {})

        mapped_product = mapped_attrs.get("product_code")
        reference_product = reference_attrs.get("product_code")

        if not mapped_product:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": "Product code not mapped"
            }

        if reference_product and str(mapped_product) != str(reference_product):
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "inconclusive",
                "evidence_text": f"Product code mismatch with reference: mapped={mapped_product}, ref={reference_product}"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": f"Product code mapped: {mapped_product}"
        }


class MAP05Rule(MappingRule):
    """MAP-05: Validate quantity field mapping."""

    def __init__(self):
        super().__init__("MAP-05", 13)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        mapped_attrs = enriched_record.get("mapped_attributes", {})
        quantity = mapped_attrs.get("quantity")

        if quantity is None:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": "Quantity field not mapped"
            }

        try:
            qty_value = float(quantity)
            if qty_value <= 0:
                return {
                    "rule_id": self.rule_id,
                    "execution_order": self.execution_order,
                    "outcome": "fail",
                    "evidence_text": f"Quantity must be positive: {qty_value}"
                }
        except (ValueError, TypeError):
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": f"Quantity format invalid: {quantity}"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": f"Quantity valid: {qty_value}"
        }


class MAP06Rule(MappingRule):
    """MAP-06: Validate price field mapping."""

    def __init__(self):
        super().__init__("MAP-06", 14)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        mapped_attrs = enriched_record.get("mapped_attributes", {})
        price = mapped_attrs.get("unit_price")

        if price is None:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": "Unit price field not mapped"
            }

        try:
            price_value = float(price)
            if price_value < 0:
                return {
                    "rule_id": self.rule_id,
                    "execution_order": self.execution_order,
                    "outcome": "fail",
                    "evidence_text": f"Unit price cannot be negative: {price_value}"
                }
        except (ValueError, TypeError):
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": f"Unit price format invalid: {price}"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": f"Unit price valid: {price_value}"
        }


class MAP07Rule(MappingRule):
    """MAP-07: Validate status code mapping."""

    def __init__(self):
        super().__init__("MAP-07", 15)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        mapped_attrs = enriched_record.get("mapped_attributes", {})
        status_code = mapped_attrs.get("status_code")

        valid_codes = {"NEW", "HOLD", "RELEASED", "CANCELLED", "COMPLETED"}

        if not status_code:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": "Status code not mapped"
            }

        if status_code not in valid_codes:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "fail",
                "evidence_text": f"Invalid status code: {status_code}"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": f"Status code valid: {status_code}"
        }


class MAP08Rule(MappingRule):
    """MAP-08: Validate location code mapping."""

    def __init__(self):
        super().__init__("MAP-08", 16)

    def evaluate(self, enriched_record: dict[str, Any]) -> dict[str, Any]:
        mapped_attrs = enriched_record.get("mapped_attributes", {})
        reference_attrs = enriched_record.get("reference_attributes", {})

        location = mapped_attrs.get("location_code")
        reference_location = reference_attrs.get("location_code")

        if not location:
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "inconclusive",
                "evidence_text": "Location code not mapped, may be optional"
            }

        if reference_location and str(location) != str(reference_location):
            return {
                "rule_id": self.rule_id,
                "execution_order": self.execution_order,
                "outcome": "inconclusive",
                "evidence_text": f"Location code mismatch with reference: mapped={location}, ref={reference_location}"
            }

        return {
            "rule_id": self.rule_id,
            "execution_order": self.execution_order,
            "outcome": "pass",
            "evidence_text": f"Location code mapped: {location}"
        }


# Registry of all MAP rules
MAP_RULES = [
    MAP01Rule(),
    MAP02Rule(),
    MAP03Rule(),
    MAP04Rule(),
    MAP05Rule(),
    MAP06Rule(),
    MAP07Rule(),
    MAP08Rule(),
]
