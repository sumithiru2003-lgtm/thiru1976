"""Rule registry with ordered execution."""

from typing import Any

from app.rules.def_rules import DEF_RULES
from app.rules.dom_wh_rules import DOM_WH_RULES
from app.rules.ex_rules import EX_RULES
from app.rules.map_rules import MAP_RULES
from app.rules.ts_rules import TS_RULES


class RuleRegistry:
    """Registry for all rule families with deterministic execution order."""

    def __init__(self):
        self._rules = []
        self._initialize_rules()

    def _initialize_rules(self):
        """Initialize rules in deterministic order: EX -> MAP -> TS -> DEF -> DOM-WH."""
        self._rules.extend(EX_RULES)
        self._rules.extend(MAP_RULES)
        self._rules.extend(TS_RULES)
        self._rules.extend(DEF_RULES)
        self._rules.extend(DOM_WH_RULES)

        self._rules.sort(key=lambda r: r.execution_order)

    def get_ordered_rules(self) -> list[Any]:
        """
        Get all rules in execution order.
        
        Returns:
            List of rule instances ordered by execution_order
        """
        return self._rules

    def get_rule_families(self) -> dict[str, list[Any]]:
        """
        Get rules grouped by family.
        
        Returns:
            Dict mapping family name to list of rule instances
        """
        return {
            "EX": EX_RULES,
            "MAP": MAP_RULES,
            "TS": TS_RULES,
            "DEF": DEF_RULES,
            "DOM-WH": DOM_WH_RULES
        }

    def evaluate_record(self, enriched_record: dict[str, Any]) -> list[dict[str, Any]]:
        """
        Evaluate all rules against an enriched record in deterministic order.
        
        Args:
            enriched_record: Dict containing source_attributes, reference_attributes,
                           mapped_attributes, derived_attributes
        
        Returns:
            List of rule evaluation results ordered by execution_order
        """
        results = []
        for rule in self._rules:
            try:
                result = rule.evaluate(enriched_record)
                results.append(result)
            except Exception as e:
                results.append({
                    "rule_id": rule.rule_id,
                    "execution_order": rule.execution_order,
                    "outcome": "fail",
                    "evidence_text": f"Rule execution error: {str(e)}"
                })
        return results

    def get_rule_by_id(self, rule_id: str) -> Any:
        """
        Get a specific rule by its ID.
        
        Args:
            rule_id: Rule identifier (e.g., "EX-01", "MAP-05")
        
        Returns:
            Rule instance or None if not found
        """
        for rule in self._rules:
            if rule.rule_id == rule_id:
                return rule
        return None

    def get_execution_order(self) -> list[str]:
        """
        Get list of rule IDs in execution order.
        
        Returns:
            List of rule IDs ordered by execution_order
        """
        return [rule.rule_id for rule in self._rules]
