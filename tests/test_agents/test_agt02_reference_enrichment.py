"""Tests for AGT-02 Reference Enrichment Agent."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.agents.agt02_reference_enrichment import AGT02ReferenceEnrichmentAgent
from app.domain.contracts import EnrichedRecord, Input137Record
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


def test_agt02_agent_initialization(session):
    """Test AGT-02 agent can be initialized."""
    agent = AGT02ReferenceEnrichmentAgent(session)
    assert agent is not None
    assert agent.session == session
    assert agent.reference_tool is not None
    assert agent.record_repo is not None


def test_enrich_record_with_reference_key(session):
    """Test enrichment of a record with reference key."""
    agent = AGT02ReferenceEnrichmentAgent(session)

    input_record = Input137Record(
        trace_id="RUN-001-000001",
        run_id="RUN-001",
        sequence_number=1,
        raw_record="A" * 137,
        source_attributes={"reference_key": "REF12345"},
    )

    enriched = agent.enrich_record(input_record)

    assert isinstance(enriched, EnrichedRecord)
    assert enriched.trace_id == input_record.trace_id
    assert enriched.run_id == input_record.run_id
    assert enriched.source_attributes == input_record.source_attributes


def test_enrich_record_without_reference_key(session):
    """Test enrichment of a record without reference key."""
    agent = AGT02ReferenceEnrichmentAgent(session)

    input_record = Input137Record(
        trace_id="RUN-001-000002",
        run_id="RUN-001",
        sequence_number=2,
        raw_record="B" * 137,
        source_attributes={},
    )

    enriched = agent.enrich_record(input_record)

    assert isinstance(enriched, EnrichedRecord)
    assert enriched.enrichment_status == "failed"
