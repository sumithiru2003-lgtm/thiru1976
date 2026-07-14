"""MCP-T03: Reference lookup tool."""

from pathlib import Path
from typing import Any


class ReferenceLookupResult:
    """Result of 111-byte reference lookup."""

    def __init__(
        self,
        reference_key: str,
        lookup_status: str,
        raw_111_record: str | None = None,
        reference_attributes: dict[str, Any] | None = None,
        ambiguity_reason: str | None = None
    ):
        self.reference_key = reference_key
        self.lookup_status = lookup_status
        self.raw_111_record = raw_111_record
        self.reference_attributes = reference_attributes or {}
        self.ambiguity_reason = ambiguity_reason


class ReferenceLookupTool:
    """
    MCP-T03: Reference lookup for 111-byte VSAM reference records.
    
    Responsibilities:
    - Lookup reference data by key
    - Parse 111-byte reference records
    - Flag missing, invalid, stale, or ambiguous references
    """

    def __init__(self, reference_cache: dict[str, str] | None = None):
        self.reference_cache = reference_cache or {}
        self.record_length = 111

    def lookup(self, reference_key: str) -> ReferenceLookupResult:
        """
        Lookup reference record by key.
        
        Args:
            reference_key: Reference key to lookup
        
        Returns:
            ReferenceLookupResult with lookup status and data
        """
        if not reference_key or reference_key.strip() == '':
            return ReferenceLookupResult(
                reference_key=reference_key,
                lookup_status="missing",
                ambiguity_reason="Reference key is empty"
            )

        raw_record = self.reference_cache.get(reference_key)

        if raw_record is None:
            return ReferenceLookupResult(
                reference_key=reference_key,
                lookup_status="missing",
                ambiguity_reason=f"Reference key '{reference_key}' not found in cache"
            )

        if len(raw_record) != self.record_length:
            return ReferenceLookupResult(
                reference_key=reference_key,
                lookup_status="invalid",
                raw_111_record=raw_record,
                ambiguity_reason=f"Reference record length {len(raw_record)} != {self.record_length}"
            )

        reference_attrs = self.parse_111_reference(raw_record)

        status = reference_attrs.get("status")
        if status == "STALE":
            return ReferenceLookupResult(
                reference_key=reference_key,
                lookup_status="stale",
                raw_111_record=raw_record,
                reference_attributes=reference_attrs,
                ambiguity_reason="Reference data marked as stale"
            )

        return ReferenceLookupResult(
            reference_key=reference_key,
            lookup_status="found",
            raw_111_record=raw_record,
            reference_attributes=reference_attrs
        )

    def parse_111_reference(self, raw_reference: str) -> dict[str, Any]:
        """
        Parse 111-byte reference record.
        
        Args:
            raw_reference: Raw 111-byte reference string
        
        Returns:
            Dict of reference attributes
        """
        if len(raw_reference) != self.record_length:
            return {}

        return {
            "reference_key": raw_reference[0:10].strip(),
            "product_code": raw_reference[10:25].strip(),
            "customer_id": raw_reference[25:40].strip(),
            "location_code": raw_reference[40:50].strip(),
            "warehouse_id": raw_reference[50:60].strip(),
            "assigned_owner": raw_reference[60:75].strip(),
            "status": raw_reference[75:85].strip(),
            "reference_timestamp": raw_reference[85:100].strip(),
            "metadata_flags": raw_reference[100:111].strip()
        }

    def load_reference_cache(self, reference_file_path: str):
        """
        Load reference data into cache from file.
        
        Args:
            reference_file_path: Path to reference file
        """
        path = Path(reference_file_path)

        if not path.exists():
            return

        with open(path, 'rb') as f:
            file_bytes = f.read()

        offset = 0
        while offset < len(file_bytes):
            record_bytes = file_bytes[offset:offset + self.record_length]

            if len(record_bytes) == self.record_length:
                try:
                    record_str = record_bytes.decode('utf-8', errors='replace')
                except Exception:
                    record_str = record_bytes.decode('latin-1')

                ref_attrs = self.parse_111_reference(record_str)
                ref_key = ref_attrs.get("reference_key")

                if ref_key:
                    self.reference_cache[ref_key] = record_str

            offset += self.record_length
