from dataclasses import dataclass, field
from datetime import date
from functools import reduce
from operator import mul

from src.data.models.cw_warnings import (
    OverlapConflictCw,
    OverlapConflictRequest,
    OverlapConflictResult,
    OverlapConflictWarning,
)


def _get_start_end(cws: list[OverlapConflictCw]) -> tuple[date, date]:
    # work in dates to keep arithmetic simple
    start = min(x.start.date() for x in cws)
    end = max(x.end.date() for x in cws)
    return (start, end)


@dataclass
class DailyWork:
    """Aggregation of expected daily work for every possible coursework."""

    # list of courseworks and the number of time worked on them
    cws: list[tuple[OverlapConflictCw, float]] = field(default_factory=list)

    def sort(self) -> None:
        """Sort daily workload for each coursework."""
        self.cws.sort(key=lambda x: x[1], reverse=True)


def find_overlap_issues(request: OverlapConflictRequest) -> OverlapConflictResult:
    """Return problematic overlapping courseworks.

    Given a list of courseworks, their durations and their 'weights', this
    function finds potentially problematic overlaps between pairs of courseworks
    that may cause too much work.
    This function computes the average work *per day* required to complete
    a coursework. For each day it sums the average workloads, resulting in a
    sort of daily work density.
    Any day that exceeds a certain limit (taking
    into consideration cw weightings and mutex courseworks and limitations on
    the number of courseworks one can take) will be flagged as problematic,
    and the respective courseworks will be reported.

    """
    if len(request.courseworks) == 0:
        return OverlapConflictResult(warnings=[])

    (start, end) = _get_start_end(request.courseworks)
    no_days = (end - start).days + 1  # inclusive number of days

    daily_work = [DailyWork() for _ in range(no_days)]

    warnings: list[OverlapConflictWarning] = []
    # keep track of already reported groups of modules so we don't add
    # duplicate warnings for the same combination across multiple days
    reported_groups: set[tuple[str, ...]] = set()

    # go through each coursework and add its work to `daily_work`
    for cw in request.courseworks:
        start_idx = (cw.start.date() - start).days
        end_idx = (cw.end.date() - start).days
        # number of days this coursework spans (inclusive)
        span_days = end_idx - start_idx + 1
        if span_days <= 0:
            continue

        avg_daily_work_mins = float(cw.expected_time) / float(span_days)
        avg_daily_work = (cw, avg_daily_work_mins)

        for i in range(start_idx, end_idx + 1):
            daily_work[i].cws.append(avg_daily_work)

    # now for each day find the highest possible workload
    for day in daily_work:
        # sort by average daily work (highest first)
        day.cws.sort(key=lambda x: x[1], reverse=True)

        if not day.cws:
            continue

        first_module = day.cws[0][0].module
        d = request.config.xor

        # bind `first_module` and `d` into defaults to avoid closure loop-variable
        # issues flagged by linters when used inside comprehensions
        def is_mutex(
            entry: tuple[OverlapConflictCw, float],
            first: str = first_module,
            xor_map: dict[str, frozenset[str]] = d,
        ) -> bool:
            mod = entry[0].module
            return (first in xor_map.get(mod, set())) or (mod in xor_map.get(first, set()))

        without_mutexes = [x for x in day.cws if not is_mutex(x)]
        top_n = without_mutexes[: request.config.conc_mods]

        # now compute how much work this creates
        total_work = sum(x[1] for x in top_n)
        if total_work > request.config.max_daily_work:
            # flag this as an issue
            # for now just calculate the weight as the product of constituent
            # weights
            total_weight = reduce(mul, (x[0].weight for x in top_n))
            cws = [x[0] for x in top_n]
            # deduplicate by module group (sorted tuple) so the same group
            # isn't reported multiple times across different days
            group_key = tuple(sorted(c.module for c in cws))
            if group_key not in reported_groups:
                warnings.append(OverlapConflictWarning(cws=cws, weight=total_weight))
                reported_groups.add(group_key)

    return OverlapConflictResult(warnings=warnings)
