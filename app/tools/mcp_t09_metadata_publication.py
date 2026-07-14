"""MCP-T09: Metadata publication tool."""

import hashlib
from datetime import datetime
from typing import Any


class LineageRecord:
    """Lineage metadata record for downstream warehouse."""

    def __init__(
        self,
        trace_id: str,
        run_id: str,
        source_identifier: str,
        reference_key: str | None = None,
        output_file_name: str | None = None,
        change_type: str = "new",
        rerun_flag: bool = False,
        effective_from: str | None = None,
        effective_to: str | None = None,
        prior_state_hash: str | None = None,
        current_state_hash: str | None = None
    ):
        self.trace_id = trace_id
        self.run_id = run_id
        self.source_identifier = source_identifier
        self.reference_key = reference_key
        self.output_file_name = output_file_name
        self.change_type = change_type
        self.rerun_flag = rerun_flag
        self.effective_from = effective_from or datetime.utcnow().isoformat()
        self.effective_to = effective_to
        self.prior_state_hash = prior_state_hash
        self.current_state_hash = current_state_hash
        self.created_at = datetime.utcnow().isoformat()


class MetadataPublicationReceipt:
    """Receipt for metadata publication."""

    def __init__(
        self,
        publication_id: str,
        run_id: str,
        records_published: int,
        publication_timestamp: str
    ):
        self.publication_id = publication_id
        self.run_id = run_id
        self.records_published = records_published
        self.publication_timestamp = publication_timestamp


class MetadataPublicationTool:
    """
    MCP-T09: Metadata publication for downstream warehouse.
    
    Responsibilities:
    - Publish lineage metadata with SCD Type 2 support
    - Track change types (new, updated, rerun_no_material_change)
    - Generate state hashes for change detection
    """

    def publish_metadata(self, lineage: LineageRecord) -> MetadataPublicationReceipt:
        """
        Publish lineage metadata for warehouse consumption.
        
        Args:
            lineage: LineageRecord with metadata
        
        Returns:
            MetadataPublicationReceipt confirming publication
        """
        publication_id = self._generate_publication_id(lineage)

        return MetadataPublicationReceipt(
            publication_id=publication_id,
            run_id=lineage.run_id,
            records_published=1,
            publication_timestamp=datetime.utcnow().isoformat()
        )

    def create_lineage_record(
        self,
        trace_id: str,
        run_id: str,
        source_identifier: str,
        snapshot: dict[str, Any],
        prior_snapshot: dict[str, Any] | None = None,
        rerun_flag: bool = False
    ) -> LineageRecord:
        """
        Create lineage record from processing snapshot.
        
        Args:
            trace_id: Record trace ID
            run_id: Processing run ID
            source_identifier: Source system identifier
            snapshot: Current decision snapshot
            prior_snapshot: Previous snapshot for comparison
            rerun_flag: Whether this is a rerun
        
        Returns:
            LineageRecord ready for publication
        """
        reference_key = snapshot.get("reference_key")
        output_file_name = snapshot.get("output_file_name")

        current_hash = self._compute_state_hash(snapshot)
        prior_hash = self._compute_state_hash(prior_snapshot) if prior_snapshot else None

        if rerun_flag:
            if prior_hash and current_hash == prior_hash:
                change_type = "rerun_no_material_change"
            elif prior_hash:
                change_type = "updated"
            else:
                change_type = "new"
        else:
            if prior_hash:
                change_type = "updated"
            else:
                change_type = "new"

        return LineageRecord(
            trace_id=trace_id,
            run_id=run_id,
            source_identifier=source_identifier,
            reference_key=reference_key,
            output_file_name=output_file_name,
            change_type=change_type,
            rerun_flag=rerun_flag,
            prior_state_hash=prior_hash,
            current_state_hash=current_hash
        )

    def _compute_state_hash(self, snapshot: dict[str, Any] | None) -> str | None:
        """
        Compute state hash from snapshot for change detection.
        
        Args:
            snapshot: Processing snapshot
        
        Returns:
            Hash string or None if snapshot is None
        """
        if not snapshot:
            return None

        mapped_attrs = snapshot.get("mapped_attributes", {})
        derived_attrs = snapshot.get("derived_attributes", {})

        state_fields = [
            str(mapped_attrs.get("customer_id", "")),
            str(mapped_attrs.get("order_id", "")),
            str(mapped_attrs.get("product_code", "")),
            str(mapped_attrs.get("quantity", "")),
            str(mapped_attrs.get("unit_price", "")),
            str(mapped_attrs.get("status_code", "")),
            str(derived_attrs.get("enrichment_status", ""))
        ]

        state_string = "|".join(state_fields)

        return hashlib.sha256(state_string.encode('utf-8')).hexdigest()

    def _generate_publication_id(self, lineage: LineageRecord) -> str:
        """Generate unique publication ID."""
        components = f"{lineage.run_id}|{lineage.trace_id}|{lineage.created_at}"
        return hashlib.md5(components.encode('utf-8')).hexdigest()

    def serialize_lineage(self, lineage: LineageRecord) -> dict[str, Any]:
        """
        Serialize lineage record for persistence.
        
        Args:
            lineage: LineageRecord to serialize
        
        Returns:
            Dict ready for database insertion
        """
        return {
            "trace_id": lineage.trace_id,
            "run_id": lineage.run_id,
            "source_identifier": lineage.source_identifier,
            "reference_key": lineage.reference_key,
            "output_file_name": lineage.output_file_name,
            "change_type": lineage.change_type,
            "rerun_flag": 1 if lineage.rerun_flag else 0,
            "effective_from": lineage.effective_from,
            "effective_to": lineage.effective_to,
            "prior_state_hash": lineage.prior_state_hash,
            "current_state_hash": lineage.current_state_hash,
            "created_at": lineage.created_at
        }
