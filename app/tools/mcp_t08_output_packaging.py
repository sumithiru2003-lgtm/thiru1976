"""MCP-T08: Output packaging tool."""

from datetime import datetime
from pathlib import Path
from typing import Any


class OutputFileDescriptor:
    """Descriptor for generated output file."""

    def __init__(
        self,
        run_id: str,
        output_file_name: str,
        record_count: int,
        file_size: int,
        created_at: str
    ):
        self.run_id = run_id
        self.output_file_name = output_file_name
        self.record_count = record_count
        self.file_size = file_size
        self.created_at = created_at


class OutputPackagingTool:
    """
    MCP-T08: Output packaging for 187-byte records.
    
    Responsibilities:
    - Format 187-byte output records
    - Write output files to outbound workspace
    - Track output generation status
    """

    def __init__(self, workspace_root: str = "workspace"):
        self.workspace_root = Path(workspace_root)
        self.outbound_dir = self.workspace_root / "outbound"
        self.record_length = 187

    def format_187_record(self, snapshot: dict[str, Any]) -> str | None:
        """
        Format 187-byte output record from decision snapshot.
        
        Args:
            snapshot: Rule decision snapshot with mapped attributes and disposition
        
        Returns:
            187-byte formatted record string, or None if not eligible
        """
        disposition = snapshot.get("disposition")

        if disposition != "auto_complete":
            return None

        mapped_attrs = snapshot.get("mapped_attributes", {})
        derived_attrs = snapshot.get("derived_attributes", {})

        record_parts = [
            self._pad_field(mapped_attrs.get("record_id", ""), 15),
            self._pad_field(mapped_attrs.get("customer_id", ""), 15),
            self._pad_field(mapped_attrs.get("order_id", ""), 15),
            self._pad_field(mapped_attrs.get("product_code", ""), 15),
            self._pad_field(str(mapped_attrs.get("quantity", "")), 15),
            self._pad_field(str(mapped_attrs.get("unit_price", "")), 15),
            self._pad_field(mapped_attrs.get("status_code", ""), 10),
            self._pad_field(mapped_attrs.get("location_code", ""), 10),
            self._pad_field(mapped_attrs.get("warehouse_id", ""), 10),
            self._pad_field(derived_attrs.get("processing_timestamp", ""), 20),
            self._pad_field(derived_attrs.get("enrichment_status", ""), 20),
            self._pad_field(derived_attrs.get("validation_flag", ""), 10),
            self._pad_field(derived_attrs.get("metadata_hash", ""), 32)
        ]

        formatted = "".join(record_parts)

        if len(formatted) != self.record_length:
            raise ValueError(f"Formatted record length {len(formatted)} != {self.record_length}")

        return formatted

    def _pad_field(self, value: str, width: int) -> str:
        """Pad field to specified width with spaces."""
        return str(value).ljust(width)[:width]

    def write_output(self, run_id: str, records: list[str]) -> OutputFileDescriptor:
        """
        Write 187-byte records to output file.
        
        Args:
            run_id: Processing run ID
            records: List of 187-byte formatted record strings
        
        Returns:
            OutputFileDescriptor with file metadata
        """
        self.outbound_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        output_file_name = f"output_{run_id}_{timestamp}.dat"
        output_path = self.outbound_dir / output_file_name

        file_bytes = "".join(records).encode('utf-8')

        with open(output_path, 'wb') as f:
            f.write(file_bytes)

        file_size = output_path.stat().st_size

        return OutputFileDescriptor(
            run_id=run_id,
            output_file_name=output_file_name,
            record_count=len(records),
            file_size=file_size,
            created_at=datetime.utcnow().isoformat()
        )

    def validate_output_record(self, formatted_record: str) -> dict[str, Any]:
        """
        Validate 187-byte output record structure.
        
        Args:
            formatted_record: Formatted 187-byte record
        
        Returns:
            Dict with is_valid, validation_message
        """
        if len(formatted_record) != self.record_length:
            return {
                "is_valid": False,
                "validation_message": f"Record length {len(formatted_record)} != {self.record_length}"
            }

        if formatted_record.strip() == '':
            return {
                "is_valid": False,
                "validation_message": "Record contains only whitespace"
            }

        return {
            "is_valid": True,
            "validation_message": "Output record structure valid"
        }

    def batch_format_records(self, snapshots: list[dict[str, Any]]) -> list[str]:
        """
        Format multiple snapshots into 187-byte records.
        
        Args:
            snapshots: List of decision snapshots
        
        Returns:
            List of formatted 187-byte records (only eligible records)
        """
        formatted_records = []

        for snapshot in snapshots:
            try:
                formatted = self.format_187_record(snapshot)
                if formatted:
                    formatted_records.append(formatted)
            except Exception:
                continue

        return formatted_records
