"""Tests for AGT-01 Intake Validation Agent."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.agents.agt01_intake_validation import AGT01IntakeValidationAgent
from app.domain.contracts import ValidationResult
from app.domain.models import Base


@pytest.fixture
def session():
    """Create in-memory database session for testing."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()


def test_agt01_agent_initialization(session):
    """Test AGT-01 agent can be initialized."""
    agent = AGT01IntakeValidationAgent(session)
    assert agent is not None
    assert agent.session == session
    assert agent.input_tool is not None
    assert agent.parser_tool is not None
    assert agent.record_repo is not None


def test_validate_record_valid(session):
    """Test validation of a valid 137-byte record."""
    agent = AGT01IntakeValidationAgent(session)

    # Create a valid 137-byte record (exact length)
    raw_record = "A" * 137

    result = agent.validate_record(raw_record)

    assert isinstance(result, ValidationResult)
    assert result.is_valid is True
    assert result.failure_code is None
    assert result.failure_detail is None


def test_validate_record_invalid_length(session):
    """Test validation of an invalid-length record."""
    agent = AGT01IntakeValidationAgent(session)

    # Create an invalid record (wrong length)
    raw_record = "A" * 100

    result = agent.validate_record(raw_record)

    assert isinstance(result, ValidationResult)
    assert result.is_valid is False
    assert result.failure_code is not None
    assert "137" in str(result.failure_detail)
