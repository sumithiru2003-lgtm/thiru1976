"""AGT-01: Intake Validation Agent.

Responsible for ingesting 137-byte input files, assigning trace identifiers,
validating structural integrity, and persisting input records and validation results.
"""

from sqlalchemy.orm import Session

from app.domain.contracts import Input137Record, ValidationResult
from app.domain.errors import ValidationError
from app.repositories.record_repository import RecordRepository
from app.tools.mcp_t01_input_acquisition import InputAcquisitionTool
from app.tools.mcp_t02_fixed_length_parser import FixedLengthParserTool


class AGT01IntakeValidationAgent:
    """
    AGT-01 Intake Validation Agent.

    Role: File Intake and Structural Validation Specialist
    Goal: Ensure all 137-byte input records pass structural validation before enrichment
    Backstory: You are a rigorous data quality specialist with 10 years of experience
               in high-volume fixed-format file processing. You validate every byte,
               reject malformed records early, and maintain 100% trace coverage.

    Interface:
        - ingest_file(run_id, file_path) -> list[Input137Record]
        - validate_record(raw_record) -> ValidationResult
    """

    def __init__(
        self,
        session: Session,
        input_tool: InputAcquisitionTool | None = None,
        parser_tool: FixedLengthParserTool | None = None,
        record_repo: RecordRepository | None = None,
    ):
        """
        Initialize AGT-01 with MCP tool adapters and repository dependencies.

        Args:
            session: Database session for record persistence
            input_tool: MCP-T01 Input acquisition tool
            parser_tool: MCP-T02 Fixed-length parser tool
            record_repo: Record repository for database access
        """
        self.session = session
        self.input_tool = input_tool or InputAcquisitionTool()
        self.parser_tool = parser_tool or FixedLengthParserTool()
        self.record_repo = record_repo or RecordRepository(session)

    def ingest_file(self, run_id: str, file_path: str) -> list[Input137Record]:
        """
        Ingest 137-byte input file and create validated input records.

        Args:
            run_id: Processing run identifier
            file_path: Path to 137-byte input file

        Returns:
            List of Input137Record objects with trace_id assigned

        Raises:
            ValidationError: If file structure is invalid
        """
        # Step 1: Acquire file and validate structure
        self.input_tool.acquire(file_path, run_id)

        # Step 2: Split file into 137-byte records
        raw_records = self.parser_tool.split_137_records(file_path)

        # Step 3: Validate and persist each record
        input_records = []
        for sequence_number, raw_record in enumerate(raw_records, start=1):
            # Generate trace_id for this record
            trace_id = f"{run_id}-{sequence_number:06d}"

            # Validate structural integrity
            validation_result = self.validate_record(raw_record)
            validation_result.trace_id = trace_id

            # Extract source attributes if valid
            source_attributes = {}
            if validation_result.is_valid:
                try:
                    source_attributes = self.parser_tool.extract_source_attributes(raw_record)
                except Exception as e:
                    validation_result.is_valid = False
                    validation_result.failure_code = "ATTR_EXTRACT_FAILURE"
                    validation_result.failure_detail = str(e)

            # Create Input137Record
            input_record = Input137Record(
                trace_id=trace_id,
                run_id=run_id,
                sequence_number=sequence_number,
                raw_record=raw_record,
                source_attributes=source_attributes,
            )

            # Persist input record
            self.record_repo.create_record(
                trace_id=trace_id,
                run_id=run_id,
                sequence_number=sequence_number,
                raw_137_record=raw_record,
                source_attributes=source_attributes,
            )

            # Persist validation result
            self.record_repo.create_validation(
                trace_id=trace_id,
                run_id=run_id,
                is_valid=validation_result.is_valid,
                failure_code=validation_result.failure_code,
                failure_detail=validation_result.failure_detail,
            )

            input_records.append(input_record)

        return input_records

    def validate_record(self, raw_record: str) -> ValidationResult:
        """
        Validate structural integrity of a 137-byte raw record.

        Args:
            raw_record: Raw 137-byte record string

        Returns:
            ValidationResult with is_valid flag and failure details
        """
        try:
            self.parser_tool.validate_137_structure(raw_record)
            return ValidationResult(
                trace_id="",  # Will be assigned by caller
                is_valid=True,
            )
        except ValidationError as e:
            return ValidationResult(
                trace_id="",
                is_valid=False,
                failure_code=e.error_code or "STRUCTURAL_VALIDATION_FAILURE",
                failure_detail=str(e),
            )
        except Exception as e:
            return ValidationResult(
                trace_id="",
                is_valid=False,
                failure_code="UNEXPECTED_VALIDATION_ERROR",
                failure_detail=str(e),
            )
