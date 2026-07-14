"""Tests for rule registry and execution."""

from app.rules.registry import RuleRegistry
from app.rules.thresholds import ThresholdEvaluator


def test_rule_registry_initialization():
    """Test rule registry initializes with all rule families."""
    registry = RuleRegistry()
    rules = registry.get_ordered_rules()

    assert len(rules) == 22

    rule_ids = [rule.rule_id for rule in rules]
    assert "EX-01" in rule_ids
    assert "EX-08" in rule_ids
    assert "MAP-01" in rule_ids
    assert "MAP-08" in rule_ids
    assert "TS-01" in rule_ids
    assert "TS-03" in rule_ids
    assert "DEF-01" in rule_ids
    assert "DEF-02" in rule_ids
    assert "DOM-WH-01" in rule_ids


def test_rule_execution_order():
    """Test rules are ordered correctly: EX -> MAP -> TS -> DEF -> DOM-WH."""
    registry = RuleRegistry()
    rules = registry.get_ordered_rules()

    ex_max_order = max(r.execution_order for r in rules if r.rule_id.startswith("EX-"))
    map_min_order = min(r.execution_order for r in rules if r.rule_id.startswith("MAP-"))
    map_max_order = max(r.execution_order for r in rules if r.rule_id.startswith("MAP-"))
    ts_min_order = min(r.execution_order for r in rules if r.rule_id.startswith("TS-"))
    ts_max_order = max(r.execution_order for r in rules if r.rule_id.startswith("TS-"))
    def_min_order = min(r.execution_order for r in rules if r.rule_id.startswith("DEF-"))
    def_max_order = max(r.execution_order for r in rules if r.rule_id.startswith("DEF-"))
    dom_min_order = min(r.execution_order for r in rules if r.rule_id == "DOM-WH-01")

    assert ex_max_order < map_min_order
    assert map_max_order < ts_min_order
    assert ts_max_order < def_min_order
    assert def_max_order < dom_min_order


def test_evaluate_record():
    """Test evaluating a record through all rules."""
    registry = RuleRegistry()

    enriched_record = {
        "source_attributes": {
            "exception_code": "EXC001",
            "status": "active",
            "exception_timestamp": "2026-07-14T10:00:00Z",
            "exception_description": "Test exception description",
            "created_timestamp": "2026-07-01T10:00:00Z",
            "customer_id": "CUST001"
        },
        "reference_attributes": {
            "product_code": "PROD001",
            "customer_id": "CUST001",
            "reference_timestamp": "2026-06-01T10:00:00Z"
        },
        "mapped_attributes": {
            "customer_id": "CUST001",
            "order_id": "ORD001",
            "product_code": "PROD001",
            "quantity": "100",
            "unit_price": "50.00",
            "status_code": "HOLD"
        },
        "derived_attributes": {
            "priority_level": "high"
        }
    }

    results = registry.evaluate_record(enriched_record)

    assert len(results) == 22
    assert all("rule_id" in r for r in results)
    assert all("execution_order" in r for r in results)
    assert all("outcome" in r for r in results)
    assert all("evidence_text" in r for r in results)


def test_threshold_evaluator_th01():
    """Test TH-01 threshold evaluation (exclusion > 25%)."""
    evaluator = ThresholdEvaluator()

    rule_outcomes = [
        {"rule_id": "EX-01", "outcome": "pass"},
        {"rule_id": "EX-02", "outcome": "pass"},
        {"rule_id": "EX-03", "outcome": "fail"},
        {"rule_id": "EX-04", "outcome": "fail"}
    ]

    result = evaluator.evaluate_th01(rule_outcomes)

    assert result["threshold_id"] == "TH-01"
    assert result["measured_value"] == 0.5
    assert result["state"] == "fail"


def test_threshold_evaluator_th02():
    """Test TH-02 threshold evaluation (UNKNOWN > 10%)."""
    evaluator = ThresholdEvaluator()

    rule_outcomes = [
        {"rule_id": "EX-01", "outcome": "pass"},
        {"rule_id": "EX-02", "outcome": "inconclusive"},
        {"rule_id": "EX-03", "outcome": "inconclusive"},
        {"rule_id": "EX-04", "outcome": "pass"}
    ]

    result = evaluator.evaluate_th02(rule_outcomes)

    assert result["threshold_id"] == "TH-02"
    assert result["measured_value"] == 0.5
    assert result["state"] == "review"


def test_disposition_determination():
    """Test disposition determination from rules and thresholds."""
    evaluator = ThresholdEvaluator()

    rule_outcomes_pass = [
        {"rule_id": "EX-01", "outcome": "pass"},
        {"rule_id": "EX-02", "outcome": "pass"}
    ]
    threshold_outcomes_pass = [
        {"threshold_id": "TH-01", "state": "pass"},
        {"threshold_id": "TH-02", "state": "pass"}
    ]

    disposition = evaluator.determine_disposition(rule_outcomes_pass, threshold_outcomes_pass)
    assert disposition == "auto_complete"

    rule_outcomes_fail = [
        {"rule_id": "EX-01", "outcome": "fail"},
        {"rule_id": "EX-02", "outcome": "pass"}
    ]

    disposition = evaluator.determine_disposition(rule_outcomes_fail, threshold_outcomes_pass)
    assert disposition == "blocked"

    threshold_outcomes_review = [
        {"threshold_id": "TH-01", "state": "pass"},
        {"threshold_id": "TH-02", "state": "review"}
    ]

    disposition = evaluator.determine_disposition(rule_outcomes_pass, threshold_outcomes_review)
    assert disposition == "review_required"


def test_get_rule_by_id():
    """Test retrieving specific rule by ID."""
    registry = RuleRegistry()

    rule = registry.get_rule_by_id("EX-01")
    assert rule is not None
    assert rule.rule_id == "EX-01"
    assert rule.execution_order == 1

    rule = registry.get_rule_by_id("NONEXISTENT")
    assert rule is None


def test_get_rule_families():
    """Test getting rules grouped by family."""
    registry = RuleRegistry()
    families = registry.get_rule_families()

    assert "EX" in families
    assert "MAP" in families
    assert "TS" in families
    assert "DEF" in families
    assert "DOM-WH" in families

    assert len(families["EX"]) == 8
    assert len(families["MAP"]) == 8
    assert len(families["TS"]) == 3
    assert len(families["DEF"]) == 2
    assert len(families["DOM-WH"]) == 1
