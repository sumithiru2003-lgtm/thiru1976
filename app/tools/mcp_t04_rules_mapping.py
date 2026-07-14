"""MCP-T04: Rules mapping and execution tool."""

from typing import Any

from app.rules.registry import RuleRegistry


class OrderedRuleResults:
    """Ordered results from rule execution."""

    def __init__(self, rule_outcomes: list[dict[str, Any]]):
        self.rule_outcomes = rule_outcomes
        self.total_rules = len(rule_outcomes)
        self.pass_count = sum(1 for r in rule_outcomes if r.get("outcome") == "pass")
        self.fail_count = sum(1 for r in rule_outcomes if r.get("outcome") == "fail")
        self.inconclusive_count = sum(1 for r in rule_outcomes if r.get("outcome") == "inconclusive")


class RulesMappingTool:
    """
    MCP-T04: Rules execution and mapping tool.
    
    Responsibilities:
    - Execute ordered rule families (EX, MAP, TS, DEF, DOM-WH)
    - Maintain deterministic execution order
    - Collect rule outcomes and evidence
    """

    def __init__(self):
        self.rule_registry = RuleRegistry()

    def execute_rules(
        self,
        record: dict[str, Any],
        ordered_rule_ids: list[str] = None
    ) -> OrderedRuleResults:
        """
        Execute rules against enriched record in deterministic order.
        
        Args:
            record: Enriched record with source, reference, mapped, derived attributes
            ordered_rule_ids: Optional list of specific rule IDs to execute.
                            If None, executes all registered rules.
        
        Returns:
            OrderedRuleResults with all rule outcomes
        """
        if ordered_rule_ids:
            rule_outcomes = self._execute_specific_rules(record, ordered_rule_ids)
        else:
            rule_outcomes = self.rule_registry.evaluate_record(record)

        return OrderedRuleResults(rule_outcomes)

    def _execute_specific_rules(
        self,
        record: dict[str, Any],
        rule_ids: list[str]
    ) -> list[dict[str, Any]]:
        """
        Execute specific rules by ID.
        
        Args:
            record: Enriched record
            rule_ids: List of rule IDs to execute
        
        Returns:
            List of rule outcomes in order
        """
        outcomes = []

        for rule_id in rule_ids:
            rule = self.rule_registry.get_rule_by_id(rule_id)

            if rule:
                try:
                    outcome = rule.evaluate(record)
                    outcomes.append(outcome)
                except Exception as e:
                    outcomes.append({
                        "rule_id": rule_id,
                        "execution_order": rule.execution_order,
                        "outcome": "fail",
                        "evidence_text": f"Rule execution error: {str(e)}"
                    })
            else:
                outcomes.append({
                    "rule_id": rule_id,
                    "execution_order": 0,
                    "outcome": "fail",
                    "evidence_text": f"Rule '{rule_id}' not found in registry"
                })

        return outcomes

    def get_execution_order(self) -> list[str]:
        """
        Get list of all rule IDs in execution order.
        
        Returns:
            Ordered list of rule IDs
        """
        return self.rule_registry.get_execution_order()

    def get_rule_families(self) -> dict[str, list[str]]:
        """
        Get rules grouped by family.
        
        Returns:
            Dict mapping family name to list of rule IDs
        """
        families = self.rule_registry.get_rule_families()
        return {
            family: [rule.rule_id for rule in rules]
            for family, rules in families.items()
        }
