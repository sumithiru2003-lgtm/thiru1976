"""Domain enums for status, disposition, role, and other categorical values."""

from enum import Enum


class UserRole(str, Enum):
    """User roles for authentication and authorization."""

    MANAGER = "manager"
    OPERATOR = "operator"
    DATA_STEWARD = "data_steward"
    AUDIT_REVIEWER = "audit_reviewer"
    SUPPORT_ADMIN = "support_admin"


class RunStatus(str, Enum):
    """Processing run status values."""

    RECEIVED = "received"
    VALIDATING = "validating"
    ENRICHING = "enriching"
    EVALUATING = "evaluating"
    CLASSIFYING = "classifying"
    PUBLISHING = "publishing"
    COMPLETED = "completed"
    FAILED = "failed"


class StageStatus(str, Enum):
    """Stage execution status values."""

    ENTERED = "entered"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class StageName(str, Enum):
    """Processing stage names."""

    RECEIVED = "received"
    VALIDATING = "validating"
    ENRICHING = "enriching"
    EVALUATING = "evaluating"
    CLASSIFYING = "classifying"
    PUBLISHING = "publishing"


class LookupStatus(str, Enum):
    """Reference lookup status values."""

    SUCCESS = "success"
    MISSING = "missing"
    INVALID = "invalid"
    STALE = "stale"
    AMBIGUOUS = "ambiguous"


class RuleOutcome(str, Enum):
    """Rule evaluation outcome values."""

    PASS = "pass"
    FAIL = "fail"
    INCONCLUSIVE = "inconclusive"


class ThresholdState(str, Enum):
    """Threshold evaluation state values."""

    PASS = "pass"
    REVIEW = "review"
    FAIL = "fail"


class Disposition(str, Enum):
    """Record disposition classification values."""

    AUTO_COMPLETE = "auto_complete"
    REVIEW_REQUIRED = "review_required"
    BLOCKED = "blocked"


class ChangeType(str, Enum):
    """Lineage change type values."""

    NEW = "new"
    UPDATED = "updated"
    RERUN_NO_MATERIAL_CHANGE = "rerun_no_material_change"


class EventType(str, Enum):
    """Audit event type values."""

    STAGE_ENTERED = "stage_entered"
    STAGE_COMPLETED = "stage_completed"
    STAGE_FAILED = "stage_failed"
    VALIDATION_COMPLETED = "validation_completed"
    ENRICHMENT_COMPLETED = "enrichment_completed"
    RULE_EVALUATION_COMPLETED = "rule_evaluation_completed"
    THRESHOLD_EVALUATION_COMPLETED = "threshold_evaluation_completed"
    DISPOSITION_CLASSIFIED = "disposition_classified"
    OUTPUT_GENERATED = "output_generated"
    METADATA_PUBLISHED = "metadata_published"
    AUDIT_VIEWED = "audit_viewed"
    EXCEPTION_VIEWED = "exception_viewed"
    RECORD_VIEWED = "record_viewed"
