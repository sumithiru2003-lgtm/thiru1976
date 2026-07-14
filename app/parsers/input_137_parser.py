"""Parser for 137-byte fixed-length input records."""


from app.domain.contracts import ValidationResult
from app.domain.errors import ParserError


class Input137Parser:
    """Parser for 137-byte fixed-length input records.

    This parser validates and extracts attributes from 137-byte order hold records.
    The exact field layout is determined by the VSAM source system specification.
    """

    RECORD_LENGTH = 137
    REQUIRED_FIELD_POSITIONS = {
        "record_type": (0, 2),
        "order_id": (2, 12),
        "customer_id": (12, 22),
        "product_code": (22, 32),
        "quantity": (32, 42),
        "hold_reason": (42, 52),
    }

    def __init__(self):
        """Initialize the 137-byte input parser."""
        pass

    def split_records(self, file_content: bytes) -> list[str]:
        """Split file content into 137-byte records.

        Args:
            file_content: Raw file bytes

        Returns:
            List of 137-byte record strings

        Raises:
            ParserError: If file length is not divisible by 137
        """
        if len(file_content) % self.RECORD_LENGTH != 0:
            raise ParserError(
                f"File length {len(file_content)} is not divisible by {self.RECORD_LENGTH}. "
                f"File may be corrupted or incomplete."
            )

        records = []
        for offset in range(0, len(file_content), self.RECORD_LENGTH):
            record_bytes = file_content[offset : offset + self.RECORD_LENGTH]
            try:
                record_str = record_bytes.decode("utf-8", errors="strict")
                records.append(record_str)
            except UnicodeDecodeError as e:
                raise ParserError(f"Failed to decode record at offset {offset}: {e}")

        return records

    def validate_structure(self, raw_record: str, trace_id: str) -> ValidationResult:
        """Validate 137-byte record structural integrity.

        Args:
            raw_record: Raw 137-character record string
            trace_id: Unique trace identifier for this record

        Returns:
            ValidationResult with is_valid flag and optional failure details
        """
        # Check exact length
        if len(raw_record) != self.RECORD_LENGTH:
            return ValidationResult(
                trace_id=trace_id,
                is_valid=False,
                failure_code="INVALID_LENGTH",
                failure_detail=f"Expected {self.RECORD_LENGTH} bytes, got {len(raw_record)}",
            )

        # Validate required field positions are present and non-empty
        for field_name, (start, end) in self.REQUIRED_FIELD_POSITIONS.items():
            field_value = raw_record[start:end].strip()
            if not field_value:
                return ValidationResult(
                    trace_id=trace_id,
                    is_valid=False,
                    failure_code="MISSING_REQUIRED_FIELD",
                    failure_detail=f"Required field '{field_name}' at positions {start}-{end} is empty",
                )

        return ValidationResult(
            trace_id=trace_id,
            is_valid=True,
        )

    def extract_source_attributes(self, raw_record: str) -> dict[str, str]:
        """Extract source attributes from validated 137-byte record.

        Args:
            raw_record: Validated 137-character record string

        Returns:
            Dictionary of extracted source attributes
        """
        attributes = {}

        for field_name, (start, end) in self.REQUIRED_FIELD_POSITIONS.items():
            attributes[field_name] = raw_record[start:end].strip()

        # Extract additional optional fields
        # These positions are placeholders and should match actual VSAM layout
        attributes["status_code"] = raw_record[52:62].strip()
        attributes["priority"] = raw_record[62:72].strip()
        attributes["ship_date"] = raw_record[72:82].strip()
        attributes["warehouse_code"] = raw_record[82:92].strip()
        attributes["customer_type"] = raw_record[92:102].strip()
        attributes["risk_category"] = raw_record[102:112].strip()
        attributes["approval_flag"] = raw_record[112:122].strip()
        attributes["timestamp"] = raw_record[122:137].strip()

        return attributes

    def parse_record(self, raw_record: str, trace_id: str) -> tuple[ValidationResult, dict[str, str] | None]:
        """Parse and validate a single 137-byte record.

        Args:
            raw_record: Raw 137-character record string
            trace_id: Unique trace identifier

        Returns:
            Tuple of (ValidationResult, source_attributes dict or None)
        """
        validation_result = self.validate_structure(raw_record, trace_id)

        if not validation_result.is_valid:
            return validation_result, None

        source_attributes = self.extract_source_attributes(raw_record)
        return validation_result, source_attributes
