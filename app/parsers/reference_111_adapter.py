"""Adapter for 111-byte fixed-length VSAM reference records."""


from app.domain.contracts import ReferenceLookupResult
from app.domain.enums import LookupStatus
from app.domain.errors import ParserError


class Reference111Adapter:
    """Adapter for 111-byte fixed-length VSAM reference records.

    This adapter parses and validates reference data used for enrichment.
    The exact field layout matches the VSAM reference system specification.
    """

    RECORD_LENGTH = 111
    REQUIRED_FIELD_POSITIONS = {
        "reference_key": (0, 10),
        "customer_segment": (10, 20),
        "product_category": (20, 30),
        "pricing_tier": (30, 40),
    }

    def __init__(self):
        """Initialize the 111-byte reference adapter."""
        pass

    def validate_length(self, raw_record: str) -> bool:
        """Validate that reference record is exactly 111 bytes.

        Args:
            raw_record: Raw reference record string

        Returns:
            True if length is valid
        """
        return len(raw_record) == self.RECORD_LENGTH

    def parse_111_reference(self, raw_record: str) -> dict[str, str]:
        """Parse 111-byte reference record into attribute dictionary.

        Args:
            raw_record: Raw 111-character reference record string

        Returns:
            Dictionary of reference attributes

        Raises:
            ParserError: If record length is invalid
        """
        if not self.validate_length(raw_record):
            raise ParserError(
                f"Reference record length {len(raw_record)} does not match " f"expected {self.RECORD_LENGTH} bytes"
            )

        attributes = {}

        for field_name, (start, end) in self.REQUIRED_FIELD_POSITIONS.items():
            attributes[field_name] = raw_record[start:end].strip()

        # Extract additional reference fields
        attributes["approval_limit"] = raw_record[40:50].strip()
        attributes["risk_score"] = raw_record[50:60].strip()
        attributes["credit_status"] = raw_record[60:70].strip()
        attributes["shipping_priority"] = raw_record[70:80].strip()
        attributes["warehouse_routing"] = raw_record[80:90].strip()
        attributes["discount_tier"] = raw_record[90:100].strip()
        attributes["last_updated"] = raw_record[100:111].strip()

        return attributes

    def lookup(
        self, reference_key: str, trace_id: str, reference_data_source: dict[str, str] | None = None
    ) -> ReferenceLookupResult:
        """Look up reference data by key.

        Args:
            reference_key: Key to look up in reference system
            trace_id: Trace identifier for this lookup
            reference_data_source: Optional mock reference data for testing

        Returns:
            ReferenceLookupResult with lookup status and attributes
        """
        # In production, this would query the actual VSAM reference system
        # For MVP, we simulate lookup with a placeholder implementation

        if not reference_key or reference_key.strip() == "":
            return ReferenceLookupResult(
                trace_id=trace_id,
                reference_key=None,
                raw_111_record=None,
                lookup_status=LookupStatus.MISSING.value,
                ambiguity_reason="Empty reference key",
                reference_attributes={},
            )

        # Simulate reference lookup
        # In production, this would be replaced with actual VSAM access
        if reference_data_source and reference_key in reference_data_source:
            raw_reference = reference_data_source[reference_key]
            try:
                attributes = self.parse_111_reference(raw_reference)
                return ReferenceLookupResult(
                    trace_id=trace_id,
                    reference_key=reference_key,
                    raw_111_record=raw_reference,
                    lookup_status=LookupStatus.SUCCESS.value,
                    reference_attributes=attributes,
                )
            except ParserError as e:
                return ReferenceLookupResult(
                    trace_id=trace_id,
                    reference_key=reference_key,
                    raw_111_record=raw_reference,
                    lookup_status=LookupStatus.INVALID.value,
                    ambiguity_reason=str(e),
                    reference_attributes={},
                )

        # Default to missing for this MVP implementation
        return ReferenceLookupResult(
            trace_id=trace_id,
            reference_key=reference_key,
            raw_111_record=None,
            lookup_status=LookupStatus.MISSING.value,
            ambiguity_reason="Reference key not found in reference system",
            reference_attributes={},
        )
