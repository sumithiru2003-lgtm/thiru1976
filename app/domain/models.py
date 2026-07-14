"""SQLAlchemy ORM models matching LLD Section 9.4 DDL."""


from sqlalchemy import (
    CheckConstraint,
    Column,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.orm import DeclarativeBase, Session, relationship, sessionmaker

from app.config import settings


class Base(DeclarativeBase):
    """Base class for all ORM models."""

    pass


class User(Base):
    """User authentication and authorization."""

    __tablename__ = "users"

    id = Column(String, primary_key=True)
    username = Column(String, nullable=False, unique=True, index=True)
    password_hash = Column(String, nullable=False)
    role = Column(
        String,
        nullable=False,
        server_default="operator",
    )
    created_at = Column(String, nullable=False)
    updated_at = Column(String, nullable=False)

    # Relationships
    audit_events = relationship("AuditEvent", back_populates="user", foreign_keys="[AuditEvent.user_id]")

    __table_args__ = (
        CheckConstraint(
            "role IN ('manager', 'operator', 'data_steward', 'audit_reviewer', 'support_admin')",
            name="check_user_role",
        ),
    )


class ProcessingRun(Base):
    """Processing run metadata and summary metrics."""

    __tablename__ = "processing_runs"

    run_id = Column(String, primary_key=True)
    rerun_of_run_id = Column(String, ForeignKey("processing_runs.run_id"), nullable=True)
    source_identifier = Column(String, nullable=False)
    input_file_path = Column(String, nullable=False)
    status = Column(String, nullable=False)
    received_at = Column(String, nullable=False)
    completed_at = Column(String, nullable=True)
    received_count = Column(Integer, nullable=False, default=0)
    valid_count = Column(Integer, nullable=False, default=0)
    invalid_count = Column(Integer, nullable=False, default=0)
    enriched_count = Column(Integer, nullable=False, default=0)
    partial_enrichment_count = Column(Integer, nullable=False, default=0)
    exception_count = Column(Integer, nullable=False, default=0)
    output_ready_count = Column(Integer, nullable=False, default=0)
    threshold_trigger_total = Column(Integer, nullable=False, default=0)
    rule_trigger_total = Column(Integer, nullable=False, default=0)

    # Relationships
    rerun_parent = relationship("ProcessingRun", remote_side=[run_id], backref="reruns")
    run_stages = relationship("RunStage", back_populates="processing_run", cascade="all, delete-orphan")
    input_records = relationship("InputRecord", back_populates="processing_run", cascade="all, delete-orphan")
    output_records = relationship("OutputRecord", back_populates="processing_run", cascade="all, delete-orphan")
    audit_events = relationship("AuditEvent", back_populates="processing_run", cascade="all, delete-orphan")
    lineage_metadata = relationship("LineageMetadata", back_populates="processing_run", cascade="all, delete-orphan")


class RunStage(Base):
    """Run stage entry/exit tracking."""

    __tablename__ = "run_stages"

    id = Column(String, primary_key=True)
    run_id = Column(String, ForeignKey("processing_runs.run_id"), nullable=False, index=True)
    stage_name = Column(String, nullable=False)
    status = Column(String, nullable=False)
    entered_at = Column(String, nullable=False)
    completed_at = Column(String, nullable=True)
    error_reason = Column(String, nullable=True)

    # Relationships
    processing_run = relationship("ProcessingRun", back_populates="run_stages")


class InputRecord(Base):
    """Raw 137-byte record persistence and source attributes."""

    __tablename__ = "input_records"

    trace_id = Column(String, primary_key=True)
    run_id = Column(String, ForeignKey("processing_runs.run_id"), nullable=False, index=True)
    sequence_number = Column(Integer, nullable=False)
    raw_137_record = Column(Text, nullable=False)
    source_key = Column(String, nullable=True)
    created_at = Column(String, nullable=False)

    # Relationships
    processing_run = relationship("ProcessingRun", back_populates="input_records")
    validation_results = relationship("ValidationResult", back_populates="input_record", cascade="all, delete-orphan")
    reference_lookups = relationship("ReferenceLookup", back_populates="input_record", cascade="all, delete-orphan")
    rule_evaluations = relationship("RuleEvaluation", back_populates="input_record", cascade="all, delete-orphan")
    threshold_evaluations = relationship(
        "ThresholdEvaluation", back_populates="input_record", cascade="all, delete-orphan"
    )
    exception_classifications = relationship(
        "ExceptionClassification", back_populates="input_record", cascade="all, delete-orphan"
    )
    output_records = relationship("OutputRecord", back_populates="input_record", cascade="all, delete-orphan")
    audit_events = relationship(
        "AuditEvent",
        back_populates="input_record",
        foreign_keys="[AuditEvent.trace_id]",
        cascade="all, delete-orphan",
    )
    lineage_metadata = relationship("LineageMetadata", back_populates="input_record", cascade="all, delete-orphan")


class ValidationResult(Base):
    """Structural validation outcomes."""

    __tablename__ = "validation_results"

    id = Column(String, primary_key=True)
    trace_id = Column(String, ForeignKey("input_records.trace_id"), nullable=False, index=True)
    is_valid = Column(Integer, nullable=False)
    failure_code = Column(String, nullable=True)
    failure_detail = Column(String, nullable=True)
    validated_at = Column(String, nullable=False)

    # Relationships
    input_record = relationship("InputRecord", back_populates="validation_results")


class ReferenceLookup(Base):
    """111-byte reference usage and outcomes."""

    __tablename__ = "reference_lookups"

    id = Column(String, primary_key=True)
    trace_id = Column(String, ForeignKey("input_records.trace_id"), nullable=False, index=True)
    reference_key = Column(String, nullable=True)
    raw_111_record = Column(Text, nullable=True)
    lookup_status = Column(String, nullable=False)
    ambiguity_reason = Column(String, nullable=True)
    looked_up_at = Column(String, nullable=False)

    # Relationships
    input_record = relationship("InputRecord", back_populates="reference_lookups")


class RuleEvaluation(Base):
    """Named rule outcomes per record."""

    __tablename__ = "rule_evaluations"

    id = Column(String, primary_key=True)
    trace_id = Column(String, ForeignKey("input_records.trace_id"), nullable=False, index=True)
    rule_id = Column(String, nullable=False)
    execution_order = Column(Integer, nullable=False)
    outcome = Column(String, nullable=False)
    evidence_text = Column(Text, nullable=False)
    evaluated_at = Column(String, nullable=False)

    # Relationships
    input_record = relationship("InputRecord", back_populates="rule_evaluations")


class ThresholdEvaluation(Base):
    """TH-01 and TH-02 outcomes per record."""

    __tablename__ = "threshold_evaluations"

    id = Column(String, primary_key=True)
    trace_id = Column(String, ForeignKey("input_records.trace_id"), nullable=False, index=True)
    threshold_id = Column(String, nullable=False)
    measured_value = Column(Float, nullable=False)
    state = Column(String, nullable=False)
    evidence_text = Column(Text, nullable=False)
    evaluated_at = Column(String, nullable=False)

    # Relationships
    input_record = relationship("InputRecord", back_populates="threshold_evaluations")

    __table_args__ = (CheckConstraint("threshold_id IN ('TH-01', 'TH-02')", name="check_threshold_id"),)


class ExceptionClassification(Base):
    """Review-required and blocked routing."""

    __tablename__ = "exception_classifications"

    id = Column(String, primary_key=True)
    trace_id = Column(String, ForeignKey("input_records.trace_id"), nullable=False, index=True)
    category = Column(String, nullable=False)
    disposition = Column(String, nullable=False)
    reason_code = Column(String, nullable=False)
    reason_message = Column(Text, nullable=False)
    created_at = Column(String, nullable=False)

    # Relationships
    input_record = relationship("InputRecord", back_populates="exception_classifications")

    __table_args__ = (CheckConstraint("disposition IN ('review_required', 'blocked')", name="check_disposition"),)


class OutputRecord(Base):
    """187-byte output and exclusion state."""

    __tablename__ = "output_records"

    id = Column(String, primary_key=True)
    trace_id = Column(String, ForeignKey("input_records.trace_id"), nullable=False, unique=True)
    run_id = Column(String, ForeignKey("processing_runs.run_id"), nullable=False, index=True)
    output_file_name = Column(String, nullable=True)
    formatted_187_record = Column(Text, nullable=True)
    output_generated = Column(Integer, nullable=False)
    exclusion_reason = Column(String, nullable=True)
    created_at = Column(String, nullable=False)

    # Relationships
    input_record = relationship("InputRecord", back_populates="output_records")
    processing_run = relationship("ProcessingRun", back_populates="output_records")


class AuditEvent(Base):
    """Processing evidence and access events."""

    __tablename__ = "audit_events"

    id = Column(String, primary_key=True)
    run_id = Column(String, ForeignKey("processing_runs.run_id"), nullable=False, index=True)
    trace_id = Column(String, ForeignKey("input_records.trace_id"), nullable=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=True)
    event_type = Column(String, nullable=False)
    stage_name = Column(String, nullable=True)
    payload_json = Column(Text, nullable=False)
    created_at = Column(String, nullable=False)

    # Relationships
    processing_run = relationship("ProcessingRun", back_populates="audit_events")
    input_record = relationship("InputRecord", back_populates="audit_events", foreign_keys=[trace_id])
    user = relationship("User", back_populates="audit_events", foreign_keys=[user_id])


class LineageMetadata(Base):
    """Source-to-output and history metadata."""

    __tablename__ = "lineage_metadata"

    id = Column(String, primary_key=True)
    trace_id = Column(String, ForeignKey("input_records.trace_id"), nullable=False, index=True)
    run_id = Column(String, ForeignKey("processing_runs.run_id"), nullable=False)
    source_identifier = Column(String, nullable=False)
    reference_key = Column(String, nullable=True)
    output_file_name = Column(String, nullable=True)
    change_type = Column(String, nullable=False)
    rerun_flag = Column(Integer, nullable=False, default=0)
    effective_from = Column(String, nullable=True)
    effective_to = Column(String, nullable=True)
    prior_state_hash = Column(String, nullable=True)
    current_state_hash = Column(String, nullable=True)
    created_at = Column(String, nullable=False)

    # Relationships
    input_record = relationship("InputRecord", back_populates="lineage_metadata")
    processing_run = relationship("ProcessingRun", back_populates="lineage_metadata")


# Database engine and session factory
def get_engine():
    """Create SQLAlchemy engine from settings."""
    return create_engine(
        settings.database_url,
        connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {},
    )


def get_session_factory():
    """Create session factory."""
    engine = get_engine()
    return sessionmaker(bind=engine, autocommit=False, autoflush=False)


def init_db():
    """Initialize database schema."""
    engine = get_engine()
    Base.metadata.create_all(engine)


def get_db() -> Session:
    """Dependency for FastAPI to get database session."""
    session_factory = get_session_factory()
    session = session_factory()
    try:
        yield session
    finally:
        session.close()
