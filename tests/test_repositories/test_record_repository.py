"""Tests for RecordRepository."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.domain.models import Base, ProcessingRun
from app.repositories.record_repository import RecordRepository


@pytest.fixture
def session():
    """Create test database session."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()

    # Create a processing run for foreign key constraint
    run = ProcessingRun(
        run_id="RUN-TEST",
        source_identifier="TEST-SOURCE",
        input_file_path="/workspace/input.txt",
        status="received",
        received_at="2024-01-01T00:00:00",
    )
    session.add(run)
    session.commit()

    yield session
    session.close()


@pytest.fixture
def record_repository(session):
    """Create RecordRepository instance."""
    return RecordRepository(session)


def test_create_record(record_repository):
    """Test creating an input record."""
    record = record_repository.create_record(
        trace_id="TRACE-001",
        run_id="RUN-TEST",
        sequence_number=1,
        raw_137_record="A" * 137,
        source_key="KEY-001",
    )

    assert record.trace_id == "TRACE-001"
    assert record.run_id == "RUN-TEST"
    assert record.sequence_number == 1
    assert len(record.raw_137_record) == 137


def test_get_record(record_repository):
    """Test retrieving a record."""
    record_repository.create_record(
        trace_id="TRACE-002",
        run_id="RUN-TEST",
        sequence_number=2,
        raw_137_record="B" * 137,
    )

    record = record_repository.get_record("TRACE-002")
    assert record is not None
    assert record.trace_id == "TRACE-002"


def test_list_records(record_repository):
    """Test listing records."""
    record_repository.create_record("TRACE-003", "RUN-TEST", 3, "C" * 137)
    record_repository.create_record("TRACE-004", "RUN-TEST", 4, "D" * 137)

    records = record_repository.list_records(run_id="RUN-TEST")
    assert len(records) >= 2


def test_create_validation(record_repository):
    """Test creating a validation result."""
    record_repository.create_record("TRACE-005", "RUN-TEST", 5, "E" * 137)

    validation = record_repository.create_validation(
        validation_id="VAL-001",
        trace_id="TRACE-005",
        is_valid=True,
    )
    assert validation.trace_id == "TRACE-005"
    assert validation.is_valid == 1


def test_create_reference_lookup(record_repository):
    """Test creating a reference lookup."""
    record_repository.create_record("TRACE-006", "RUN-TEST", 6, "F" * 137)

    lookup = record_repository.create_reference_lookup(
        lookup_id="LOOKUP-001",
        trace_id="TRACE-006",
        reference_key="REF-KEY-001",
        raw_111_record="G" * 111,
        lookup_status="found",
    )
    assert lookup.trace_id == "TRACE-006"
    assert lookup.lookup_status == "found"


def test_create_rule_evaluation(record_repository):
    """Test creating a rule evaluation."""
    record_repository.create_record("TRACE-007", "RUN-TEST", 7, "H" * 137)

    evaluation = record_repository.create_rule_evaluation(
        evaluation_id="EVAL-001",
        trace_id="TRACE-007",
        rule_id="EX-01",
        execution_order=1,
        outcome="pass",
        evidence_text="Rule passed successfully",
    )
    assert evaluation.trace_id == "TRACE-007"
    assert evaluation.rule_id == "EX-01"
    assert evaluation.outcome == "pass"


def test_create_threshold_evaluation(record_repository):
    """Test creating a threshold evaluation."""
    record_repository.create_record("TRACE-008", "RUN-TEST", 8, "I" * 137)

    evaluation = record_repository.create_threshold_evaluation(
        evaluation_id="THRESH-001",
        trace_id="TRACE-008",
        threshold_id="TH-01",
        measured_value=0.15,
        state="pass",
        evidence_text="Threshold passed",
    )
    assert evaluation.trace_id == "TRACE-008"
    assert evaluation.threshold_id == "TH-01"
    assert evaluation.measured_value == 0.15


def test_create_output(record_repository):
    """Test creating an output record."""
    record_repository.create_record("TRACE-009", "RUN-TEST", 9, "J" * 137)

    output = record_repository.create_output(
        output_id="OUT-001",
        trace_id="TRACE-009",
        run_id="RUN-TEST",
        output_generated=True,
        formatted_187_record="K" * 187,
        output_file_name="output.txt",
    )
    assert output.trace_id == "TRACE-009"
    assert output.output_generated == 1
    assert len(output.formatted_187_record) == 187


def test_batch_insert_records(record_repository):
    """Test batch inserting records."""
    records = [
        {
            "trace_id": f"TRACE-BATCH-{i}",
            "run_id": "RUN-TEST",
            "sequence_number": 100 + i,
            "raw_137_record": "L" * 137,
            "created_at": "2024-01-01T00:00:00",
        }
        for i in range(5)
    ]

    count = record_repository.batch_insert_records(records)
    assert count == 5
