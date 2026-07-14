"""Tests for RunCoordinator."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.domain.models import Base
from app.orchestration.run_coordinator import RunCoordinator


@pytest.fixture
def session():
    """Create in-memory database session for testing."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()


def test_run_coordinator_initialization(session):
    """Test run coordinator can be initialized."""
    coordinator = RunCoordinator(session)
    assert coordinator is not None
    assert coordinator.session == session
    assert coordinator.stage_machine is not None
    assert coordinator.run_repo is not None
    assert coordinator.stage_repo is not None
    assert coordinator.agt01 is not None
    assert coordinator.agt02 is not None
    assert coordinator.agt03 is not None
    assert coordinator.agt04 is not None
    assert coordinator.agt05 is not None


def test_create_run(session):
    """Test creating a new processing run."""
    coordinator = RunCoordinator(session)

    run_id = coordinator._create_run("TEST-SOURCE-001", "/test/input.dat")

    assert run_id.startswith("RUN-")
    assert len(run_id) > 10

    # Verify run was created in database
    run_status = coordinator.get_run_status(run_id)
    assert run_status["run_id"] == run_id
    assert run_status["source_identifier"] == "TEST-SOURCE-001"
    assert run_status["status"] == "received"
