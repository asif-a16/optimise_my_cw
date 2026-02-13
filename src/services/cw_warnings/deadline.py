from dataclasses import dataclass
from datetime import datetime
from src.data.models.cw_warnings import Coursework, CourseworkWarning, WarningRequest, WarningType, WarningsResult

def find_deadline_issues(request: WarningRequest) -> WarningsResult:
    """Find all deadline clashing issues within the list of courseworks."""
    clashes: dict[Coursework, dict[Coursework, float]] = {}

    for i, cw in enumerate(request.courseworks):
        # For each cw, check other cws around it and ensure that none impeed on it.
        new_clashes = assess_cw(cw, i, request.courseworks)
        for cw2, w in new_clashes:
            clashes.setdefault(cw, {}).setdefault(cw2, w)
            clashes.setdefault(cw2, {}).setdefault(cw, w)

    # Convert clashes into warnings
    warnings = []
    for cw, cs in clashes.items():
        for c, w in cs.items():
            warnings.append(CourseworkWarning(cws=[cw, c], warning_type=WarningType.DeadlineClash, weight=w))
            clashes[c].pop(cw, None)

    return WarningsResult(warnings=warnings)

def assess_cw(target: Coursework, index: int, surrounding: list[Coursework]) -> list[tuple[Coursework, float]]:
    clash_threshold = 0.05
    clashes = []

    for cw in surrounding[index:]
        clash = calculate_clash(target, cw)
        if clash < clash_threshold:
            break

        clashes.append((cw, clash))

    for cw in surrounding[index - 1:0:-1]
        clash = calculate_clash(target, cw)
        if clash < clash_threshold:
            break

        clashes.append((cw, clash))

    return clashes



def calculate_clash(cw1: Coursework, cw2: Coursework, k_days: int = 3) -> float:
    delta_t = abs((cw1.end - cw2.end).total_seconds()) / 86400

    threshold = k_days * (cw1.weight + cw2.weight)

    if delta_t == 0:
        return (cw1.weight + cw2.weight) / 2

    if delta_t >= threshold:
        return 0.0

    return max(0.0, (1 - (delta_t / threshold)) ** 2)
