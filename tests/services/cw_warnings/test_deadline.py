from datetime import UTC, datetime, timedelta

import pytest

from src.data.models.cw_warnings import DeadlineConflictCw, DeadlineConflictRequest
from src.services.cw_warnings.deadline import _calculate_clash, find_deadline_issues

# helpers


def create_cw(
    name: str,
    days_from_now: float,
    weight: float = 0.5,
    override_end: datetime | None = None,
) -> DeadlineConflictCw:
    """Helper to create a Coursework object with a fixed start and relative end."""
    base_start = datetime(2026, 1, 1, tzinfo=UTC)

    # Use override_end if provided, otherwise calculate from days_from_now
    end_date = override_end or (base_start + timedelta(days=days_from_now))

    return DeadlineConflictCw(
        name=name,
        module="TEST-101",
        start=base_start,
        end=end_date,
        weight=weight,
    )


# clash_calculation tests


def test_clash_calculation_exact_same_end_date():
    """Test that delta_t == 0 returns the average of the weights."""
    cw1 = create_cw("CW1", 10, weight=0.4)
    cw2 = create_cw("CW2", 10, weight=0.6)

    # The decay factor is 1, so it returns the average weight
    assert _calculate_clash(cw1, cw2) == pytest.approx(0.5)


def test_clash_calculation_partial_clash():
    """Test the squared decay formula for partial clashes.

    Weights sum = 1.0, k=3 -> threshold = 3.0 days.
    """
    cw1 = create_cw("CW1", 10, weight=0.5)
    target_end = cw1.end + timedelta(days=1, hours=12)  # 1.5 days delta
    cw2 = create_cw("CW2", 0, weight=0.5, override_end=target_end)

    # (1 - 1.5/3.0)^2 * 0.5 = 0.125
    assert _calculate_clash(cw1, cw2) == pytest.approx(0.125)


def test_clash_calculation_zero_clash_far_apart():
    """Test that deadlines beyond the threshold return 0.0."""
    cw1 = create_cw("CW1", 10, weight=0.5)
    cw2 = create_cw("CW2", 20, weight=0.5)

    assert _calculate_clash(cw1, cw2) == 0.0


def test_clash_weight_intensity_comparison():
    """Verify that higher weights result in higher clash scores for the same time delta."""
    heavy_1 = create_cw("Heavy 1", 10, weight=0.8)
    heavy_2 = create_cw("Heavy 2", 11, weight=0.8)  # 1 day apart

    light_1 = create_cw("Light 1", 10, weight=0.2)
    light_2 = create_cw("Light 2", 11, weight=0.2)  # 1 day apart

    score_heavy = _calculate_clash(heavy_1, heavy_2)
    score_light = _calculate_clash(light_1, light_2)

    assert score_heavy > score_light


# find_deadline_issues tests


def test_find_deadline_issues_empty_request():
    """Empty input should result in zero warnings."""
    req = DeadlineConflictRequest(courseworks=[])
    res = find_deadline_issues(req)
    assert len(res.warnings) == 0


def test_find_deadline_issues_no_self_clash():
    """A single coursework should never clash with itself.

    This tests the 'forward-only' logic fix.
    """
    cw = create_cw("Solo", 10)
    req = DeadlineConflictRequest(courseworks=[cw])
    res = find_deadline_issues(req)

    assert len(res.warnings) == 0


def test_find_deadline_issues_simple_pair():
    """Two clashing courseworks should produce exactly one warning."""
    cw1 = create_cw("A", 10, weight=0.5)
    cw2 = create_cw("B", 11, weight=0.5)

    req = DeadlineConflictRequest(courseworks=[cw1, cw2])
    res = find_deadline_issues(req)

    assert len(res.warnings) == 1
    warning = res.warnings[0]
    assert {c.name for c in warning.cws} == {"A", "B"}


def test_find_deadline_issues_deduplication():
    """Ensure we don't get duplicates (A,B) and (B,A).

    Forward-only iteration naturally handles this.
    """
    cw1 = create_cw("A", 10)
    cw2 = create_cw("B", 10.5)

    req = DeadlineConflictRequest(courseworks=[cw1, cw2])
    res = find_deadline_issues(req)

    # Should only see one warning despite them being very close
    assert len(res.warnings) == 1


def test_find_deadline_issues_chain_clash():
    """Test a chain: A-B-C.

    If A clashes with B, and B clashes with C, and A is close enough to C.
    """
    cw1 = create_cw("A", 10)
    cw2 = create_cw("B", 11)
    cw3 = create_cw("C", 12)

    req = DeadlineConflictRequest(courseworks=[cw1, cw2, cw3])
    res = find_deadline_issues(req)

    # Pairs expected: (A,B), (A,C), (B,C)
    assert len(res.warnings) == 3

    pairs = [{c.name for c in w.cws} for w in res.warnings]
    assert {"A", "B"} in pairs
    assert {"B", "C"} in pairs
    assert {"A", "C"} in pairs


def test_find_deadline_issues_optimization_cutoff():
    """Check that the 'break' optimization works.

    If A is far from B, we shouldn't even check if A is far from C.
    """
    cw1 = create_cw("A", 10)
    cw2 = create_cw("B", 50)  # Very far
    cw3 = create_cw("C", 51)  # Close to B, but A shouldn't see it

    req = DeadlineConflictRequest(courseworks=[cw1, cw2, cw3])
    res = find_deadline_issues(req)

    assert len(res.warnings) == 1
    assert {c.name for c in res.warnings[0].cws} == {"B", "C"}


def test_warning_request_sorting_integration():
    """Ensure that even if the input list is unsorted, the analysis works because WarningRequest sorts them."""
    cw_late = create_cw("Late", 20)
    cw_early = create_cw("Early", 10)

    # Input unsorted
    req = DeadlineConflictRequest(courseworks=[cw_late, cw_early])

    # Internal sorting makes it [Early, Late]
    res = find_deadline_issues(req)  # noqa: F841

    # If they were unsorted, forward-only logic might miss the clash
    # if k_days was small.
    assert req.courseworks[0].name == "Early"
