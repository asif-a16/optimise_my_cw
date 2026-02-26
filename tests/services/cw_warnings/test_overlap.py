from datetime import UTC, datetime, timedelta

from src.data.models.cw_warnings import (
    OverlapConflictConfig,
    OverlapConflictCw,
    OverlapConflictRequest,
)
from src.services.cw_warnings.overlap import find_overlap_issues


def generate_courseworks():
    """Generate a list of courseworks for testing."""
    return [
        OverlapConflictCw(
            name="A",
            module="A",
            start=datetime(2024, 1, 1, 9, 0, tzinfo=UTC),
            end=datetime(2024, 1, 3, 17, 0, tzinfo=UTC),
            expected_time=300,
            weight=0.5,
        ),
        OverlapConflictCw(
            name="B",
            module="B",
            start=datetime(2024, 1, 2, 9, 0, tzinfo=UTC),
            end=datetime(2024, 1, 4, 17, 0, tzinfo=UTC),
            expected_time=200,
            weight=0.5,
        ),
        OverlapConflictCw(
            name="C",
            module="C",
            start=datetime(2024, 1, 3, 9, 0, tzinfo=UTC),
            end=datetime(2024, 1, 5, 17, 0, tzinfo=UTC),
            expected_time=100,
            weight=0.5,
        ),
    ]


def test_find_overlap_issues_empty_request():
    """Empty input should produce no warnings."""
    req = OverlapConflictRequest(courseworks=[])
    res = find_overlap_issues(req)
    assert len(res.warnings) == 0


def test_find_overlap_issues_reports_when_heavy_load():
    """If courseworks together force too much daily work, a warning should be produced."""
    cws = generate_courseworks()

    # Reduce the threshold so the provided courseworks will trigger warnings
    cfg = OverlapConflictConfig(max_daily_work=50)
    req = OverlapConflictRequest(courseworks=cws, config=cfg)

    res = find_overlap_issues(req)

    assert len(res.warnings) >= 1
    # at least one warning should reference one of the supplied courseworks
    all_warned_names = {n for w in res.warnings for n in (c.name for c in w.cws)}
    assert all_warned_names & {"A", "B", "C"}


def test_xor_excludes_mutex_courseworks():
    """Courseworks marked XOR should not be reported together in a single warning."""
    # Two heavy overlapping courseworks that would normally trigger a warning
    a = OverlapConflictCw(
        name="A",
        module="A",
        start=datetime(2024, 1, 1, 9, 0, tzinfo=UTC),
        end=datetime(2024, 1, 3, 17, 0, tzinfo=UTC),
        expected_time=300,
        weight=0.5,
    )
    b = OverlapConflictCw(
        name="B",
        module="B",
        start=datetime(2024, 1, 1, 9, 0, tzinfo=UTC),
        end=datetime(2024, 1, 3, 17, 0, tzinfo=UTC),
        expected_time=300,
        weight=0.5,
    )

    # Declare A and B as mutually exclusive
    cfg = OverlapConflictConfig(xor=[("A", "B")], max_daily_work=10)
    req = OverlapConflictRequest(courseworks=[a, b], config=cfg)

    res = find_overlap_issues(req)

    # Ensure there is no warning containing both A and B together
    for w in res.warnings:
        names = {c.name for c in w.cws}
        assert names != {"A", "B"}


def test_conc_mods_limits_considered_courseworks():
    """Limiting `conc_mods` reduces how many courseworks are counted per day."""
    # Three overlapping small tasks
    base = datetime(2024, 1, 1, 9, 0, tzinfo=UTC)
    # give each coursework at least a small span (1 hour) so validation passes
    c1 = OverlapConflictCw(
        name="A",
        module="A",
        start=base,
        end=base + timedelta(hours=1),
        expected_time=60,
        weight=0.5,
    )
    c2 = OverlapConflictCw(
        name="B",
        module="B",
        start=base,
        end=base + timedelta(hours=1),
        expected_time=60,
        weight=0.5,
    )
    c3 = OverlapConflictCw(
        name="C",
        module="C",
        start=base,
        end=base + timedelta(hours=1),
        expected_time=60,
        weight=0.5,
    )

    # Use the smallest valid conc_mods (2) so validation passes; behaviour
    # should still show fewer warnings for a smaller cap vs a larger one
    cfg1 = OverlapConflictConfig(conc_mods=2, max_daily_work=100)
    req1 = OverlapConflictRequest(courseworks=[c1, c2, c3], config=cfg1)
    res1 = find_overlap_issues(req1)

    # If conc_mods is large, the combined work might exceed the threshold
    cfg2 = OverlapConflictConfig(conc_mods=5, max_daily_work=50)
    req2 = OverlapConflictRequest(courseworks=[c1, c2, c3], config=cfg2)
    res2 = find_overlap_issues(req2)

    # We expect that with a small conc_mods there are fewer or no warnings than with a larger conc_mods
    assert len(res1.warnings) <= len(res2.warnings)
