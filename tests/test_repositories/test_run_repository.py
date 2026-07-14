"""Tests for RunRepository."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.domain.models import Base
from app.repositories.run_repository import RunRepository


@pytest.fixture
def session():
    """Create test database session."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture
def run_repository(session):
    """Create RunRepository instance."""
    return RunRepository(session)


def test_create_run(run_repository):
    """Test creating a processing run."""
    run = run_repository.create_run(
        run_id="RUN-001",
        source_identifier="TEST-SOURCE",
        input_file_path="/workspace/input.txt",
    )

    assert run.run_id == "RUN-001"
    assert run.source_identifier == "TEST-SOURCE"
    assert run.status == "received"
    assert run.received_count == 0


def test_get_run(run_repository):
    """Test retrieving a run."""
    run_repository.create_run(
        run_id="RUN-002",
        source_identifier="TEST-SOURCE",
        input_file_path="/workspace/input.txt",
    )

    run = run_repository.get_run("RUN-002")
    assert run is not None
    assert run.run_id == "RUN-002"


def test_update_run_status(run_repository):
    """Test updating run status."""
    run_repository.create_run(
        run_id="RUN-003",
        source_identifier="TEST-SOURCE",
        input_file_path="/workspace/input.txt",
    )

    updated = run_repository.update_run_status("RUN-003", "completed", "2024-01-01T12:00:00")
    assert updated.status == "completed"
    assert updated.completed_at == "2024-01-01T12:00:00"


def test_update_run_metrics(run_repository):
    """Test updating run metrics."""
    run_repository.create_run(
        run_id="RUN-004",
        source_identifier="TEST-SOURCE",
        input_file_path="/workspace/input.txt",
    )

    updated = run_repository.update_run_metrics(
        "RUN-004",
        received_count=100,
        valid_count=95,
        invalid_count=5,
    )
    assert updated.received_count == 100
    assert updated.valid_count == 95
    assert updated.invalid_count == 5


def test_list_runs(run_repository):
    """Test listing runs."""
    run_repository.create_run("RUN-005", "TEST-SOURCE", "/workspace/input.txt")
    run_repository.create_run("RUN-006", "TEST-SOURCE", "/workspace/input.txt")

    runs = run_repository.list_runs(limit=10)
    assert len(runs) >= 2


def test_create_stage(run_repository):
    """Test creating a run stage."""
    run_repository.create_run("RUN-007", "TEST-SOURCE", "/workspace/input.txt")

    stage = run_repository.create_stage(
        run_id="RUN-007",
        stage_id="STAGE-001",
        stage_name="validating",
    )
    assert stage.run_id == "RUN-007"
    assert stage.stage_name == "validating"
    assert stage.status == "in_progress"


def test_get_stages(run_repository):
    """Test retrieving stages for a run."""
    run_repository.create_run("RUN-008", "TEST-SOURCE", "/workspace/input.txt")
    run_repository.create_stage("RUN-008", "STAGE-002", "validating")
    run_repository.create_stage("RUN-008", "STAGE-003", "enriching")

    stages = run_repository.get_stages("RUN-008")
    assert len(stages) == 2
