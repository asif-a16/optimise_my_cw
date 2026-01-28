class WorkloadError(Exception):
    """Raised when the daily workload exceeds the limit.

    Attributes:
        message (str): Explanation of the error.
        conflict_details (dict, optional): Detailed breakdown of the conflict.
    """

    def __init__(self, message: str, conflict_details: dict | None = None) -> None:  # noqa: D107
        super().__init__(message)
        self.conflict_details = conflict_details or {}
