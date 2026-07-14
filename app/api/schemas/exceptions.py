"""
Exception queue request and response schemas.
"""


from pydantic import BaseModel


class ExceptionQueueItem(BaseModel):
    """Exception queue item schema."""
    trace_id: str
    run_id: str
    category: str
    disposition: str
    reason_code: str
    reason_message: str
    threshold_code: str | None = None
    rule_code: str | None = None

    class Config:
        from_attributes = True


class ExceptionListResponse(BaseModel):
    """Paginated exception list response."""
    items: list[ExceptionQueueItem]
    total: int
    page: int
    page_size: int
