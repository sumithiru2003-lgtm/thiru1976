"""AGT-02: Reference Enrichment Agent.

Responsible for 111-byte VSAM reference lookups, enriching records with reference attributes,
and persisting reference lookup results including missing/invalid/stale/ambiguous states.
"""

from sqlalchemy.orm import Session

from app.domain.contracts import EnrichedRecord, Input137Record, ReferenceLookupResult
from app.domain.enums import LookupStatus
from app.repositories.record_repository import RecordRepository
from app.tools.mcp_t03_reference_lookup import ReferenceLookupTool


class AGT02ReferenceEnrichmentAgent:
    """
    AGT-02 Reference Enrichment Agent.

    Role: Reference Data Integration Specialist
    Goal: Enrich input records with 111-byte VSAM reference context
    Backstory: You are a data integration specialist with 12 years of experience
               in legacy system integration. You handle missing, invalid, stale, and
               ambiguous reference data gracefully, flagging every non-success lookup
               with explicit reasons for downstream exception handling.

    Interface:
        - enrich_record(record: Input137Record) -> EnrichedRecord
    """

    def __init__(
        self,
        session: Session,
        reference_tool: ReferenceLookupTool | None = None,
        record_repo: RecordRepository | None = None,
    ):
        """
        Initialize AGT-02 with reference lookup tool and repository dependencies.

        Args:
            session: Database session for record persistence
            reference_tool: MCP-T03 Reference lookup tool
            record_repo: Record repository for database access
        """
        self.session = session
        self.reference_tool = reference_tool or ReferenceLookupTool()
        self.record_repo = record_repo or RecordRepository(session)

    def enrich_record(self, record: Input137Record) -> EnrichedRecord:
        """
        Enrich input record with 111-byte VSAM reference data.

        Args:
            record: Validated Input137Record with source attributes

        Returns:
            EnrichedRecord with reference attributes, mapped attributes, and enrichment status
        """
        # Step 1: Extract reference key from source attributes
        reference_key = record.source_attributes.get("reference_key")

        # Initialize enriched record with source attributes
        enriched = EnrichedRecord(
            trace_id=record.trace_id,
            run_id=record.run_id,
            sequence_number=record.sequence_number,
            source_attributes=record.source_attributes.copy(),
            enrichment_status="partial",
        )

        # Step 2: Perform reference lookup if reference key exists
        if not reference_key:
            lookup_result = ReferenceLookupResult(
                trace_id=record.trace_id,
                reference_key=None,
                raw_111_record=None,
                lookup_status=LookupStatus.MISSING.value,
                ambiguity_reason="NO_REFERENCE_KEY_IN_SOURCE",
            )
        else:
            lookup_result = self.reference_tool.lookup(reference_key)
            lookup_result.trace_id = record.trace_id

        # Step 3: Persist reference lookup result
        self.record_repo.create_reference_lookup(
            trace_id=record.trace_id,
            run_id=record.run_id,
            reference_key=lookup_result.reference_key,
            raw_111_record=lookup_result.raw_111_record,
            lookup_status=lookup_result.lookup_status,
            ambiguity_reason=lookup_result.ambiguity_reason,
            reference_attributes=lookup_result.reference_attributes,
        )

        # Step 4: Apply reference attributes to enriched record
        if lookup_result.lookup_status == LookupStatus.SUCCESS.value:
            enriched.reference_attributes = lookup_result.reference_attributes.copy()
            enriched.enrichment_status = "complete"

            # Step 5: Apply mapping transformations (reference -> mapped)
            enriched.mapped_attributes = self._apply_mapping_rules(
                enriched.source_attributes,
                enriched.reference_attributes,
            )

            # Step 6: Derive computed attributes
            enriched.derived_attributes = self._derive_attributes(
                enriched.source_attributes,
                enriched.reference_attributes,
                enriched.mapped_attributes,
            )
        else:
            # Enrichment failed due to reference lookup issue
            enriched.enrichment_status = "failed"

        return enriched

    def _apply_mapping_rules(
        self,
        source_attributes: dict[str, str],
        reference_attributes: dict[str, str],
    ) -> dict[str, str]:
        """
        Apply mapping transformations from reference attributes.

        Args:
            source_attributes: Source record attributes
            reference_attributes: Reference record attributes

        Returns:
            Dictionary of mapped attributes
        """
        mapped = {}

        # Mapping rule examples (simplified placeholders):
        # In production, these would be pulled from mapping rules engine
        if "customer_code" in reference_attributes:
            mapped["mapped_customer_code"] = reference_attributes["customer_code"]

        if "product_code" in reference_attributes:
            mapped["mapped_product_code"] = reference_attributes["product_code"]

        # Copy forward commonly used reference fields
        for key in ["warehouse_code", "priority_flag", "shipping_method"]:
            if key in reference_attributes:
                mapped[f"mapped_{key}"] = reference_attributes[key]

        return mapped

    def _derive_attributes(
        self,
        source_attributes: dict[str, str],
        reference_attributes: dict[str, str],
        mapped_attributes: dict[str, str],
    ) -> dict[str, str]:
        """
        Derive computed attributes from source, reference, and mapped data.

        Args:
            source_attributes: Source record attributes
            reference_attributes: Reference record attributes
            mapped_attributes: Mapped attributes

        Returns:
            Dictionary of derived attributes
        """
        derived = {}

        # Derivation rule examples (simplified placeholders):
        # In production, these would be computed based on business logic

        # Derive shipping tier
        if "shipping_method" in mapped_attributes:
            method = mapped_attributes["shipping_method"]
            if method in ["EXPRESS", "OVERNIGHT"]:
                derived["shipping_tier"] = "HIGH"
            elif method in ["STANDARD", "GROUND"]:
                derived["shipping_tier"] = "MEDIUM"
            else:
                derived["shipping_tier"] = "LOW"

        # Derive priority classification
        if "priority_flag" in reference_attributes:
            derived["priority_classification"] = (
                "URGENT" if reference_attributes["priority_flag"] == "Y" else "NORMAL"
            )

        return derived
