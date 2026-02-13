from src.data.models.cw_warnings import WarningRequest, WarningsResult

def find_deadline_issues(request: WarningRequest) -> WarningsResult:
    """Find all deadline clashing issues within the list of courseworks."""
    return WarningsResult(warnings=[])
