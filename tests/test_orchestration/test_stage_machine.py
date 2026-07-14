"""Tests for StageMachine."""

import pytest

from app.domain.enums import RunStatus
from app.orchestration.stage_machine import StageMachine


def test_stage_machine_initialization():
    """Test stage machine can be initialized."""
    sm = StageMachine()
    assert sm is not None
    assert sm.allowed_transitions is not None
    assert sm.stage_sequence is not None


def test_allowed_transitions_map():
    """Test allowed transitions map is correct."""
    sm = StageMachine()

    # Test valid transitions
    assert sm.can_transition(RunStatus.RECEIVED.value, RunStatus.VALIDATING.value) is True
    assert sm.can_transition(RunStatus.VALIDATING.value, RunStatus.ENRICHING.value) is True
    assert sm.can_transition(RunStatus.ENRICHING.value, RunStatus.EVALUATING.value) is True
    assert sm.can_transition(RunStatus.EVALUATING.value, RunStatus.CLASSIFYING.value) is True
    assert sm.can_transition(RunStatus.CLASSIFYING.value, RunStatus.PUBLISHING.value) is True
    assert sm.can_transition(RunStatus.PUBLISHING.value, RunStatus.COMPLETED.value) is True

    # Test failure transitions
    assert sm.can_transition(RunStatus.RECEIVED.value, RunStatus.FAILED.value) is True
    assert sm.can_transition(RunStatus.VALIDATING.value, RunStatus.FAILED.value) is True
    assert sm.can_transition(RunStatus.ENRICHING.value, RunStatus.FAILED.value) is True


def test_invalid_transitions():
    """Test invalid transitions are blocked."""
    sm = StageMachine()

    # Cannot skip stages
    assert sm.can_transition(RunStatus.RECEIVED.value, RunStatus.ENRICHING.value) is False
    assert sm.can_transition(RunStatus.VALIDATING.value, RunStatus.EVALUATING.value) is False

    # Cannot transition from terminal states
    assert sm.can_transition(RunStatus.COMPLETED.value, RunStatus.VALIDATING.value) is False
    assert sm.can_transition(RunStatus.FAILED.value, RunStatus.VALIDATING.value) is False


def test_get_next_stage():
    """Test getting next stage in sequence."""
    sm = StageMachine()

    assert sm.get_next_stage("received") == "validating"
    assert sm.get_next_stage("validating") == "enriching"
    assert sm.get_next_stage("enriching") == "evaluating"
    assert sm.get_next_stage("evaluating") == "classifying"
    assert sm.get_next_stage("classifying") == "publishing"
    assert sm.get_next_stage("publishing") is None


def test_validate_transition_success():
    """Test validate_transition succeeds for valid transitions."""
    sm = StageMachine()

    # Should not raise
    sm.validate_transition(RunStatus.RECEIVED.value, RunStatus.VALIDATING.value)


def test_validate_transition_failure():
    """Test validate_transition raises error for invalid transitions."""
    sm = StageMachine()

    with pytest.raises(ValueError) as excinfo:
        sm.validate_transition(RunStatus.RECEIVED.value, RunStatus.ENRICHING.value)

    assert "Invalid transition" in str(excinfo.value)


def test_is_terminal_status():
    """Test terminal status detection."""
    sm = StageMachine()

    assert sm.is_terminal_status(RunStatus.COMPLETED.value) is True
    assert sm.is_terminal_status(RunStatus.FAILED.value) is True
    assert sm.is_terminal_status(RunStatus.RECEIVED.value) is False
    assert sm.is_terminal_status(RunStatus.VALIDATING.value) is False


def test_get_initial_stage():
    """Test getting initial stage."""
    sm = StageMachine()

    assert sm.get_initial_stage() == "received"
