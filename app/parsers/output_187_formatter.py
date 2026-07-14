"""Formatter for 187-byte fixed-length output records."""


from app.domain.contracts import Output187Record, RuleDecisionSnapshot
from app.domain.errors import OutputFormattingError


class Output187Formatter:
    """Formatter for 187-byte fixed-length output records.

    This formatter produces enriched output records for eligible records
    that have passed all validation, enrichment, rules, and thresholds.
    """

    RECORD_LENGTH = 187
    OUTPUT_FIELD_POSITIONS = {
        "record_type": (0, 2),
        "order_id": (2, 12),
        "customer_id": (12, 22),
        "product_code": (22, 32),
        "quantity": (32, 42),
        "enriched_segment": (42, 52),
        "enriched_category": (52, 62),
        "enriched_tier": (62, 72),
        "approval_limit": (72, 82),
        "risk_score": (82, 92),
        "credit_status": (92, 102),
        "shipping_priority": (102, 112),
        "warehouse_routing": (112, 122),
        "discount_tier": (122, 132),
        "rule_status": (132, 142),
        "threshold_status": (142, 152),
        "disposition": (152, 162),
        "processed_timestamp": (162, 177),
        "checksum": (177, 187),
    }

    def __init__(self):
        """Initialize the 187-byte output formatter."""
        pass

    def format_187_record(
        self,
        snapshot: RuleDecisionSnapshot,
        source_attributes: dict[str, str],
        reference_attributes: dict[str, str],
        mapped_attributes: dict[str, str],
        derived_attributes: dict[str, str],
    ) -> Output187Record:
        """Format a 187-byte output record from decision snapshot and enrichment data.

        Args:
            snapshot: Complete rule and threshold decision snapshot
            source_attributes: Original source record attributes
            reference_attributes: Reference enrichment attributes
            mapped_attributes: Mapped transformation attributes
            derived_attributes: Derived calculation attributes

        Returns:
            Output187Record with formatted 187-byte record

        Raises:
            OutputFormattingError: If output formatting fails
        """
        if not snapshot.is_output_eligible():
            return Output187Record(
                trace_id=snapshot.trace_id,
                formatted_record="",
                output_generated=False,
                exclusion_reason=f"Disposition {snapshot.disposition} is not eligible for output",
            )

        try:
            # Build output record field by field
            record_parts = []

            # Source fields
            record_parts.append(self._pad_field(source_attributes.get("record_type", "OR"), 2))
            record_parts.append(self._pad_field(source_attributes.get("order_id", ""), 10))
            record_parts.append(self._pad_field(source_attributes.get("customer_id", ""), 10))
            record_parts.append(self._pad_field(source_attributes.get("product_code", ""), 10))
            record_parts.append(self._pad_field(source_attributes.get("quantity", ""), 10))

            # Enriched reference fields
            record_parts.append(self._pad_field(reference_attributes.get("customer_segment", ""), 10))
            record_parts.append(self._pad_field(reference_attributes.get("product_category", ""), 10))
            record_parts.append(self._pad_field(reference_attributes.get("pricing_tier", ""), 10))
            record_parts.append(self._pad_field(reference_attributes.get("approval_limit", ""), 10))
            record_parts.append(self._pad_field(reference_attributes.get("risk_score", ""), 10))
            record_parts.append(self._pad_field(reference_attributes.get("credit_status", ""), 10))
            record_parts.append(self._pad_field(reference_attributes.get("shipping_priority", ""), 10))
            record_parts.append(self._pad_field(reference_attributes.get("warehouse_routing", ""), 10))
            record_parts.append(self._pad_field(reference_attributes.get("discount_tier", ""), 10))

            # Processing status fields
            rule_status = self._summarize_rule_status(snapshot)
            threshold_status = self._summarize_threshold_status(snapshot)
            record_parts.append(self._pad_field(rule_status, 10))
            record_parts.append(self._pad_field(threshold_status, 10))
            record_parts.append(self._pad_field(snapshot.disposition.upper(), 10))

            # Timestamp and checksum
            from datetime import datetime

            timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
            record_parts.append(self._pad_field(timestamp, 15))

            # Simple checksum placeholder
            checksum = "0000000000"
            record_parts.append(checksum)

            formatted_record = "".join(record_parts)

            # Validate output length
            if len(formatted_record) != self.RECORD_LENGTH:
                raise OutputFormattingError(
                    f"Formatted record length {len(formatted_record)} does not match "
                    f"expected {self.RECORD_LENGTH} bytes"
                )

            return Output187Record(
                trace_id=snapshot.trace_id,
                formatted_record=formatted_record,
                output_generated=True,
            )

        except Exception as e:
            raise OutputFormattingError(f"Failed to format output record for {snapshot.trace_id}: {e}")

    def _pad_field(self, value: str, width: int, pad_char: str = " ") -> str:
        """Pad field value to specified width.

        Args:
            value: Field value to pad
            width: Target width
            pad_char: Padding character (default space)

        Returns:
            Padded field value
        """
        value = str(value) if value is not None else ""
        if len(value) > width:
            return value[:width]
        return value.ljust(width, pad_char)

    def _summarize_rule_status(self, snapshot: RuleDecisionSnapshot) -> str:
        """Summarize rule evaluation status.

        Args:
            snapshot: Rule decision snapshot

        Returns:
            Summary status string
        """
        if not snapshot.rule_outcomes:
            return "NO_RULES"

        fail_count = sum(1 for outcome in snapshot.rule_outcomes if outcome.outcome == "fail")
        if fail_count > 0:
            return f"FAIL_{fail_count}"

        return "PASS"

    def _summarize_threshold_status(self, snapshot: RuleDecisionSnapshot) -> str:
        """Summarize threshold evaluation status.

        Args:
            snapshot: Rule decision snapshot

        Returns:
            Summary status string
        """
        if not snapshot.threshold_outcomes:
            return "NO_TH"

        fail_count = sum(1 for outcome in snapshot.threshold_outcomes if outcome.state == "fail")
        review_count = sum(1 for outcome in snapshot.threshold_outcomes if outcome.state == "review")

        if fail_count > 0:
            return f"FAIL_{fail_count}"
        if review_count > 0:
            return f"REVIEW_{review_count}"

        return "PASS"

    def write_output(self, run_id: str, output_records: list[Output187Record], output_dir: str) -> str:
        """Write output records to 187-byte output file.

        Args:
            run_id: Processing run identifier
            output_records: List of formatted output records
            output_dir: Output directory path

        Returns:
            Output file path

        Raises:
            OutputFormattingError: If file write fails
        """
        import os
        from datetime import datetime

        timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
        output_filename = f"output_{run_id}_{timestamp}.dat"
        output_path = os.path.join(output_dir, output_filename)

        try:
            with open(output_path, "w", encoding="utf-8") as f:
                for record in output_records:
                    if record.output_generated:
                        f.write(record.formatted_record)
                        # No newline - fixed-length records are concatenated

            return output_path

        except Exception as e:
            raise OutputFormattingError(f"Failed to write output file {output_path}: {e}")
