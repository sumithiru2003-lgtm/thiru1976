"""MCP-T02: Fixed-length parser tool."""

from typing import Any


class ValidationResult:
    """Result of record structural validation."""

    def __init__(
        self,
        is_valid: bool,
        failure_code: str = None,
        failure_detail: str = None
    ):
        self.is_valid = is_valid
        self.failure_code = failure_code
        self.failure_detail = failure_detail


class FixedLengthParserTool:
    """
    MCP-T02: Fixed-length parser for 137-byte input records.
    
    Responsibilities:
    - Split file bytes into 137-byte records
    - Validate record structure
    - Extract source attributes
    """

    def __init__(self):
        self.record_length = 137

    def split_137_records(self, file_bytes: bytes) -> list[str]:
        """
        Split file bytes into 137-byte records.
        
        Args:
            file_bytes: Raw file content
        
        Returns:
            List of 137-byte record strings
        """
        records = []
        offset = 0

        while offset < len(file_bytes):
            record_bytes = file_bytes[offset:offset + self.record_length]

            if len(record_bytes) == self.record_length:
                try:
                    record_str = record_bytes.decode('utf-8', errors='replace')
                    records.append(record_str)
                except Exception:
                    records.append(record_bytes.decode('latin-1'))

            offset += self.record_length

        return records

    def validate_137_structure(self, raw_record: str) -> ValidationResult:
        """
        Validate 137-byte record structure.
        
        Args:
            raw_record: Raw 137-byte record string
        
        Returns:
            ValidationResult indicating structural validity
        """
        if len(raw_record) != self.record_length:
            return ValidationResult(
                is_valid=False,
                failure_code="INVALID_LENGTH",
                failure_detail=f"Record length {len(raw_record)} != {self.record_length}"
            )

        if raw_record.strip() == '':
            return ValidationResult(
                is_valid=False,
                failure_code="EMPTY_RECORD",
                failure_detail="Record contains only whitespace"
            )

        record_id = raw_record[0:10].strip()
        if not record_id:
            return ValidationResult(
                is_valid=False,
                failure_code="MISSING_RECORD_ID",
                failure_detail="Record ID segment (0:10) is empty"
            )

        return ValidationResult(is_valid=True)

    def extract_source_attributes(self, raw_record: str) -> dict[str, Any]:
        """
        Extract source attributes from 137-byte record.
        
        Args:
            raw_record: Raw 137-byte record string
        
        Returns:
            Dict of extracted source attributes
        """
        if len(raw_record) != self.record_length:
            return {}

        return {
            "record_id": raw_record[0:10].strip(),
            "customer_id": raw_record[10:25].strip(),
            "order_id": raw_record[25:40].strip(),
            "product_code": raw_record[40:55].strip(),
            "quantity": raw_record[55:65].strip(),
            "unit_price": raw_record[65:80].strip(),
            "status_code": raw_record[80:90].strip(),
            "exception_code": raw_record[90:100].strip(),
            "status": raw_record[100:110].strip(),
            "exception_timestamp": raw_record[110:125].strip(),
            "exception_description": raw_record[125:137].strip()
        }

    def parse_record(self, raw_record: str) -> dict[str, Any]:
        """
        Parse 137-byte record with validation and attribute extraction.
        
        Args:
            raw_record: Raw 137-byte record string
        
        Returns:
            Dict with validation_result and source_attributes
        """
        validation = self.validate_137_structure(raw_record)

        if validation.is_valid:
            attributes = self.extract_source_attributes(raw_record)
        else:
            attributes = {}

        return {
            "validation_result": {
                "is_valid": validation.is_valid,
                "failure_code": validation.failure_code,
                "failure_detail": validation.failure_detail
            },
            "source_attributes": attributes
        }
