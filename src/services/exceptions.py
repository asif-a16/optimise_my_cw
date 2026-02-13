class WorkloadError(Exception):
    """Raised when the daily workload exceeds the limit.

    Attributes:
        message (str): Explanation of the error.
        conflict_details (dict, optional): Detailed breakdown of the conflict.
    """

    def __init__(self, message: str, conflict_details: dict | None = None) -> None:
        """Initialize the workload error.

        Args:
            message: Explanation of the error
            conflict_details: Optional detailed breakdown of the conflict
        """
        super().__init__(message)
        self.conflict_details = conflict_details or {}
