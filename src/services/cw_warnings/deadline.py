from datetime import datetime, timedelta
from typing import Final

from src.data.models.cw_warnings import (
    DeadlineConflictCw,
    DeadlineConflictRequest,
    DeadlineConflictResult,
    CourseworkWarning,
    WarningType,
)


def find_deadline_issues(request: DeadlineConflictRequest) -> DeadlineConflictResult:
    """Find unique deadline clashes using a single-pass forward-looking algorithm.

    This implementation relies on request.courseworks being sorted by end date.
    """
    warnings: list[DeadlineConflictWarning] = []
    courseworks: list[DeadlineConflictCw] = request.courseworks
    num_cw: int = len(courseworks)

    # Cutoff for considering a clash "significant"
    clash_threshold: Final[float] = 0.05

    for i in range(num_cw):
        target: DeadlineConflictCw = courseworks[i]
        cutoff_date = _reverse_date(target, clash_threshold)

        # Only look at courseworks that come AFTER the current one in the timeline.
        # This prevents (A, B) and (B, A) duplicates and skips self-clashes.
        for j in range(i + 1, num_cw):
            comparison: DeadlineConflictCw = courseworks[j]

            if comparison.end >= cutoff_date:
                break

            # Ignore any exclusive modules
            if comparison.module in request.config.xor.setdefault(target.module, frozenset()):
                continue

            weight: float = _calculate_clash(target, comparison)

            warnings.append(
                CourseworkWarning(
                    cws=[target, comparison],
                    weight=weight,
                    warning_type=WarningType.Deadline,
                ),
            )

    return DeadlineConflictResult(warnings=warnings)


def _calculate_clash(cw1: DeadlineConflictCw, cw2: DeadlineConflictCw, k_days: int = 3, falloff: int = 2) -> float:
    """Calculate the clash weight between 2 courseworks.

    The resultant weight will depend on both how close the deadlines are, and also the initial
    weights of the 2 courseworks. So a clash between a 0.4 and a 0.4 will weigh lower than a
    clash between a 1.0 and a 1.0.

    Params:
        - cw1: First coursework
        - c2: Second coursework
        - k_days: Affects how large the "well" of a coursework is, that is it affects how close together courseworks
          are allowed to be
        - falloff: Affects how quickly the weight reduces the further the courseworks are apart
    """
    delta_t: float = abs((cw1.end - cw2.end).total_seconds()) / 86400  # 86400 seconds = 1 day
    threshold: float = k_days * (cw1.weight + cw2.weight)
    average: float = (cw1.weight + cw2.weight) / 2

    return (max(0.0, (1 - (delta_t / threshold))) ** falloff) * average


def _reverse_date(target: DeadlineConflictCw, cutoff: float, k_days: int = 3) -> datetime:
    # Using 1.0 as that is the maximum impact coursework
    threshold: float = k_days * (target.weight + (1.0 - cutoff))

    return target.end + timedelta(seconds=(threshold * 86400))  # 86400 seconds = 1 day
