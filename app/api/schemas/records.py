"""
Record trace request and response schemas.
"""

from typing import Any

from pydantic import BaseModel


class SourceRecord(BaseModel):
    """Source record schema."""
    raw_137_record: str
    source_attributes: dict[str, Any]


class ValidationInfo(BaseModel):
    """Validation information schema."""
    is_valid: bool
    failures: list[str]


class EnrichmentInfo(BaseModel):
    """Enrichment information schema."""
    reference_key: str | None
    enrichment_status: str
    mapped_attributes: dict[str, Any]
    derived_attributes: dict[str, Any]


class RuleOutcomeInfo(BaseModel):
    """Rule outcome information schema."""
    rule_id: str
    outcome: str
    evidence: str


class ThresholdOutcomeInfo(BaseModel):
    """Threshold outcome information schema."""
    threshold_id: str
    measured_value: float
    state: str


class DispositionInfo(BaseModel):
    """Disposition information schema."""
    state: str
    exclusion_reason: str | None
    output_generated: bool


class LineageInfo(BaseModel):
    """Lineage information schema."""
    source_identifier: str
    output_file_name: str | None
    change_type: str
    rerun_flag: bool


class RecordTraceDetail(BaseModel):
    """Complete record trace detail schema."""
    trace_id: str
    run_id: str
    source_record: SourceRecord
    validation: ValidationInfo
    enrichment: EnrichmentInfo
    rules: list[RuleOutcomeInfo]
    thresholds: list[ThresholdOutcomeInfo]
    disposition: DispositionInfo
    lineage: LineageInfo
