"""MCP-T01: Input file acquisition tool."""

from datetime import datetime
from pathlib import Path
from typing import Any


class InputFileDescriptor:
    """Descriptor for acquired input file."""

    def __init__(
        self,
        file_path: str,
        source_identifier: str,
        file_size: int,
        acquired_at: str
    ):
        self.file_path = file_path
        self.source_identifier = source_identifier
        self.file_size = file_size
        self.acquired_at = acquired_at


class InputAcquisitionTool:
    """
    MCP-T01: Input acquisition tool for 137-byte fixed-format files.
    
    Responsibilities:
    - Acquire input files from inbound workspace
    - Validate file accessibility and size
    - Record acquisition metadata
    """

    def __init__(self, workspace_root: str = "workspace"):
        self.workspace_root = Path(workspace_root)
        self.inbound_dir = self.workspace_root / "inbound"

    def acquire(self, file_path: str, source_identifier: str) -> InputFileDescriptor:
        """
        Acquire input file and return descriptor.
        
        Args:
            file_path: Path to input file (relative or absolute)
            source_identifier: Business identifier for the source system
        
        Returns:
            InputFileDescriptor with file metadata
        
        Raises:
            FileNotFoundError: If file does not exist
            ValueError: If file is empty
        """
        path = Path(file_path)

        if not path.is_absolute():
            path = self.inbound_dir / path

        if not path.exists():
            raise FileNotFoundError(f"Input file not found: {file_path}")

        file_size = path.stat().st_size

        if file_size == 0:
            raise ValueError(f"Input file is empty: {file_path}")

        return InputFileDescriptor(
            file_path=str(path),
            source_identifier=source_identifier,
            file_size=file_size,
            acquired_at=datetime.utcnow().isoformat()
        )

    def validate_file_structure(self, file_descriptor: InputFileDescriptor) -> dict[str, Any]:
        """
        Validate that file size is divisible by 137 bytes.
        
        Args:
            file_descriptor: Acquired file descriptor
        
        Returns:
            Dict with is_valid, expected_records, validation_message
        """
        file_size = file_descriptor.file_size
        record_size = 137

        if file_size % record_size != 0:
            return {
                "is_valid": False,
                "expected_records": 0,
                "validation_message": f"File size {file_size} bytes is not divisible by {record_size} bytes"
            }

        expected_records = file_size // record_size

        return {
            "is_valid": True,
            "expected_records": expected_records,
            "validation_message": f"File structure valid: {expected_records} records expected"
        }

    def read_file_bytes(self, file_descriptor: InputFileDescriptor) -> bytes:
        """
        Read entire file as bytes.
        
        Args:
            file_descriptor: Acquired file descriptor
        
        Returns:
            File contents as bytes
        """
        with open(file_descriptor.file_path, 'rb') as f:
            return f.read()
