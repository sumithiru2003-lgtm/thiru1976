"""Domain data transfer objects and contracts."""

from dataclasses import dataclass, field


@dataclass
class Input137Record:
    """Represents a validated 137-byte input record."""

    trace_id: str
    run_id: str
    sequence_number: int
    raw_record: str
    source_attributes: dict[str, str] = field(default_factory=dict)


@dataclass
class ValidationResult:
    """Structural validation outcome."""

    trace_id: str
    is_valid: bool
    failure_code: str | None = None
    failure_detail: str | None = None


@dataclass
class ReferenceLookupResult:
    """111-byte reference lookup result."""

    trace_id: str
    reference_key: str | None
    raw_111_record: str | None
    lookup_status: str
    ambiguity_reason: str | None = None
    reference_attributes: dict[str, str] = field(default_factory=dict)


@dataclass
class EnrichedRecord:
    """Source record plus reference-derived data."""

    trace_id: str
    run_id: str
    sequence_number: int
    source_attributes: dict[str, str]
    reference_attributes: dict[str, str] = field(default_factory=dict)
    mapped_attributes: dict[str, str] = field(default_factory=dict)
    derived_attributes: dict[str, str] = field(default_factory=dict)
    enrichment_status: str = "partial"


@dataclass
class RuleOutcome:
    """Single rule evaluation outcome."""

    rule_id: str
    execution_order: int
    outcome: str
    evidence_text: str


@dataclass
class ThresholdOutcome:
    """Single threshold evaluation outcome."""

    threshold_id: str
    measured_value: float
    state: str
    evidence_text: str


@dataclass
class RuleDecisionSnapshot:
    """Complete rule and threshold evaluation results."""

    trace_id: str
    rule_outcomes: list[RuleOutcome] = field(default_factory=list)
    threshold_outcomes: list[ThresholdOutcome] = field(default_factory=list)
    disposition: str = "blocked"

    def is_output_eligible(self) -> bool:
        """Check if record is eligible for output generation."""
        return self.disposition == "auto_complete"


@dataclass
class DispositionResult:
    """Disposition classification result."""

    trace_id: str
    disposition: str
    category: str | None = None
    reason_code: str | None = None
    reason_message: str | None = None
    exclusion_reason: str | None = None


@dataclass
class Output187Record:
    """Fixed-length 187-byte output record."""

    trace_id: str
    formatted_record: str
    output_generated: bool
    exclusion_reason: str | None = None

    def serialize(self) -> str:
        """Return the formatted 187-byte record."""
        return self.formatted_record


@dataclass
class AuditEnvelope:
    """Standard audit event payload."""

    event_type: str
    run_id: str
    trace_id: str | None = None
    user_id: str | None = None
    stage_name: str | None = None
    payload: dict = field(default_factory=dict)


@dataclass
class LineageEnvelope:
    """Lineage metadata envelope."""

    trace_id: str
    run_id: str
    source_identifier: str
    reference_key: str | None = None
    output_file_name: str | None = None
    change_type: str = "new"
    rerun_flag: bool = False
    effective_from: str | None = None
    effective_to: str | None = None
    prior_state_hash: str | None = None
    current_state_hash: str | None = None


@dataclass
class InputFileDescriptor:
    """File acquisition descriptor."""

    file_path: str
    source_identifier: str
    file_size: int
    record_count: int


@dataclass
class OutputFileDescriptor:
    """Output file generation descriptor."""

    run_id: str
    output_file_name: str
    record_count: int
    file_size: int


@dataclass
class MetadataPublicationReceipt:
    """Metadata publication confirmation."""

    run_id: str
    trace_id: str
    published_at: str
    publication_status: str


@dataclass
class RecordProcessingContext:
    """Complete processing context for a single record."""

    trace_id: str
    run_id: str
    sequence_number: int
    raw_137_record: str
    source_attributes: dict[str, str] = field(default_factory=dict)
    validation_result: ValidationResult | None = None
    enrichment_result: EnrichedRecord | None = None
    rule_decision: RuleDecisionSnapshot | None = None
    disposition_result: DispositionResult | None = None
    output_record: Output187Record | None = None
