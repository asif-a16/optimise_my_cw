from dataclasses import dataclass, field
from datetime import date
from functools import reduce
from operator import mul

from src.data.models.cw_warnings import (
    CourseworkWarning,
    OverlapConflictCw,
    OverlapConflictRequest,
    OverlapConflictResult,
    WarningType,
)


def _get_start_end(cws: list[OverlapConflictCw]) -> tuple[date, date]:
    start = min(x.start for x in cws)
    end = max(x.end for x in cws)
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
    (start, end) = _get_start_end(request.courseworks)
    no_days = (end - start).days + 1  # add one for number of days *inclusive*

    daily_work = [DailyWork()] * no_days

    warnings: list[CourseworkWarning] = []

    # go through each coursework and add its work to `daily_work`
    for cw in request.courseworks:
        start_idx = (cw.start.date() - start).days
        end_idx = (end - cw.end.date()).days
        # each daily contribution is the same, averaged over each day
        no_days = end_idx - start_idx
        avg_daily_work_mins = float(cw.expected_time) / float(no_days)
        avg_daily_work = (cw, avg_daily_work_mins)

        for i in range(end_idx + 1):
            daily_work[i].cws.append(avg_daily_work)

    # now for each day find the highest possible workload
    for day in daily_work:
        # sort by average daily work
        day.cws.sort()
        # find the top 'n' offending courseworks, ignoring mutex cws
        first = day.cws[0][0]

        def mutually_exclusive(cw: OverlapConflictCw, first: str = first.module) -> bool:
            d = request.config.xor
            return (first in d[cw.module]) or (cw.module in d[first])

        without_mutexes = list(filter(lambda x: x, day.cws))
        top_n = without_mutexes[: request.config.conc_mods]

        # now compute how much work this creates
        total_work = sum(x[1] for x in top_n)
        if total_work > request.config.max_daily_work:
            # flag this as an issue
            # for now just calculate the weight as the product of constituent
            # weights
            total_weight = reduce(mul, (x[0].weight for x in top_n))
            cws = [x[0] for x in top_n]
            warnings.append(CourseworkWarning(cws=cws, weight=total_weight, warning_type=WarningType.Overlap))

    return OverlapConflictResult(warnings=warnings)
