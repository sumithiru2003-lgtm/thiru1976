"""
Run-related request and response schemas.
"""

from datetime import datetime

from pydantic import BaseModel


class RunSummary(BaseModel):
    """Run summary schema for list view."""
    run_id: str
    status: str
    received_count: int
    valid_count: int
    invalid_count: int | None = 0
    enriched_count: int | None = 0
    partial_enrichment_count: int | None = 0
    exception_count: int
    output_ready_count: int
    threshold_trigger_total: int | None = 0
    rule_trigger_total: int | None = 0
    created_at: datetime

    class Config:
        from_attributes = True


class StageInfo(BaseModel):
    """Stage information schema."""
    stage_name: str
    entered_at: datetime
    completed_at: datetime | None = None
    status: str


class RunDetail(BaseModel):
    """Run detail schema with stages and metrics."""
    run_id: str
    rerun_of_run_id: str | None = None
    source_identifier: str
    status: str
    stages: list[StageInfo]
    metrics: RunSummary


class RunExecuteRequest(BaseModel):
    """Run execution request schema."""
    input_file_path: str
    execution_mode: str = "new_run"  # new_run or rerun
    rerun_of_run_id: str | None = None


class RunExecuteResponse(BaseModel):
    """Run execution response schema."""
    run_id: str
    status: str
    message: str


class RunListResponse(BaseModel):
    """Paginated run list response."""
    items: list[RunSummary]
    total: int
    page: int
    page_size: int
