"""Custom exception classes for domain errors."""


class EnrichmentError(Exception):
    """Base exception for enrichment domain errors."""

    pass


class ValidationError(EnrichmentError):
    """Raised when record validation fails."""

    pass


class StructuralValidationError(ValidationError):
    """Raised when record structure is invalid."""

    pass


class ReferenceLookupError(EnrichmentError):
    """Raised when reference lookup fails."""

    pass


class RuleExecutionError(EnrichmentError):
    """Raised when rule execution fails."""

    pass


class ThresholdEvaluationError(EnrichmentError):
    """Raised when threshold evaluation fails."""

    pass


class OutputFormattingError(EnrichmentError):
    """Raised when output formatting fails."""

    pass


class AuthenticationError(Exception):
    """Raised when authentication fails."""

    pass


class AuthorizationError(Exception):
    """Raised when authorization fails."""

    pass


class RunCoordinationError(Exception):
    """Raised when run coordination fails."""

    pass


class StageTransitionError(RunCoordinationError):
    """Raised when invalid stage transition is attempted."""

    pass


class FileAcquisitionError(EnrichmentError):
    """Raised when file acquisition fails."""

    pass


class ParserError(EnrichmentError):
    """Raised when parsing fails."""

    pass
