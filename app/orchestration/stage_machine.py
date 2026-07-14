"""Stage machine for deterministic stage transitions.

Enforces the allowed stage progression:
received → validating → enriching → evaluating → classifying → publishing → completed/failed
"""


from app.domain.enums import RunStatus, StageName


class StageMachine:
    """
    Stage machine for deterministic stage transitions.

    Enforces strict sequential stage transitions and prevents invalid state changes.
    """

    def __init__(self):
        """Initialize stage machine with allowed transition map."""
        self.allowed_transitions: dict[str, list[str]] = {
            RunStatus.RECEIVED.value: [RunStatus.VALIDATING.value, RunStatus.FAILED.value],
            RunStatus.VALIDATING.value: [RunStatus.ENRICHING.value, RunStatus.FAILED.value],
            RunStatus.ENRICHING.value: [RunStatus.EVALUATING.value, RunStatus.FAILED.value],
            RunStatus.EVALUATING.value: [RunStatus.CLASSIFYING.value, RunStatus.FAILED.value],
            RunStatus.CLASSIFYING.value: [RunStatus.PUBLISHING.value, RunStatus.FAILED.value],
            RunStatus.PUBLISHING.value: [RunStatus.COMPLETED.value, RunStatus.FAILED.value],
            RunStatus.COMPLETED.value: [],  # Terminal state
            RunStatus.FAILED.value: [],  # Terminal state
        }

        self.stage_sequence: list[str] = [
            StageName.RECEIVED.value,
            StageName.VALIDATING.value,
            StageName.ENRICHING.value,
            StageName.EVALUATING.value,
            StageName.CLASSIFYING.value,
            StageName.PUBLISHING.value,
        ]

    def can_transition(self, from_status: str, to_status: str) -> bool:
        """
        Check if transition from one status to another is allowed.

        Args:
            from_status: Current run status
            to_status: Target run status

        Returns:
            True if transition is allowed, False otherwise
        """
        allowed = self.allowed_transitions.get(from_status, [])
        return to_status in allowed

    def get_next_stage(self, current_stage: str) -> str | None:
        """
        Get the next stage in the sequence.

        Args:
            current_stage: Current stage name

        Returns:
            Next stage name, or None if current stage is terminal
        """
        try:
            current_index = self.stage_sequence.index(current_stage)
            if current_index < len(self.stage_sequence) - 1:
                return self.stage_sequence[current_index + 1]
            return None
        except ValueError:
            return None

    def get_run_status_for_stage(self, stage_name: str) -> str:
        """
        Get the run status corresponding to a stage name.

        Args:
            stage_name: Stage name

        Returns:
            Corresponding run status
        """
        # Map stage names to run statuses
        stage_to_status = {
            StageName.RECEIVED.value: RunStatus.RECEIVED.value,
            StageName.VALIDATING.value: RunStatus.VALIDATING.value,
            StageName.ENRICHING.value: RunStatus.ENRICHING.value,
            StageName.EVALUATING.value: RunStatus.EVALUATING.value,
            StageName.CLASSIFYING.value: RunStatus.CLASSIFYING.value,
            StageName.PUBLISHING.value: RunStatus.PUBLISHING.value,
        }
        return stage_to_status.get(stage_name, RunStatus.RECEIVED.value)

    def validate_transition(self, from_status: str, to_status: str) -> None:
        """
        Validate transition and raise error if invalid.

        Args:
            from_status: Current run status
            to_status: Target run status

        Raises:
            ValueError: If transition is not allowed
        """
        if not self.can_transition(from_status, to_status):
            allowed = self.allowed_transitions.get(from_status, [])
            raise ValueError(
                f"Invalid transition from {from_status} to {to_status}. "
                f"Allowed transitions: {allowed}"
            )

    def get_initial_stage(self) -> str:
        """
        Get the initial stage for a new run.

        Returns:
            Initial stage name
        """
        return self.stage_sequence[0]

    def is_terminal_status(self, status: str) -> bool:
        """
        Check if a status is terminal (no further transitions allowed).

        Args:
            status: Run status to check

        Returns:
            True if status is terminal, False otherwise
        """
        return status in [RunStatus.COMPLETED.value, RunStatus.FAILED.value]
