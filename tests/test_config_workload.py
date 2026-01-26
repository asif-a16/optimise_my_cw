import pytest

from src.models import Config, DayOfWeek


def test_workload_low_preset():
    """Test Low mode (approx. 2 hours/day).  # noqa: D205, D415
    Logic: Weekday 120mins, Weekend 120mins.
    Weekday End at 22:00 -> Start 20:00 (20-22)
    Weekend End at 19:00 -> Start 17:00 (17-19)
    """
    config = Config(workload_level="low")

    # 1. Verify fields are correctly populated (via expand_workload validator)
    assert config.preferred_weekday_minutes == 120  # noqa: PLR2004
    assert config.preferred_weekend_minutes == 120  # noqa: PLR2004

    # 2. Verify generated weekly_availability
    # Check Monday (Day 0)
    mon_slots = [slot for slot in config.weekly_availability if slot[0] == 0]
    assert len(mon_slots) == 1
    day, start, end = mon_slots[0]
    assert start == 20  # noqa: PLR2004
    assert end == 22  # noqa: PLR2004

    # Check Saturday (Day 5)
    sat_slots = [slot for slot in config.weekly_availability if slot[0] == 5]  # noqa: PLR2004
    day, start, end = sat_slots[0]  # noqa: RUF059
    assert start == 17  # noqa: PLR2004
    assert end == 19  # noqa: PLR2004


def test_workload_high_preset():
    """Test High mode.  # noqa: D205, D415
    Logic: Weekday 360mins (6h), Weekend 480mins (8h).
    Weekday End 22:00 -> Start 16:00
    Weekend End 19:00 -> Start 11:00
    """
    config = Config(workload_level="high")

    assert config.preferred_weekday_minutes == 360  # noqa: PLR2004
    assert config.preferred_weekend_minutes == 480  # noqa: PLR2004

    # Verify Monday (Day 0)
    mon_slot = next(slot for slot in config.weekly_availability if slot[0] == 0)
    assert mon_slot == (0, 16, 22)  # 16:00 to 22:00 = 6 hours

    # Verify Saturday (Day 5)
    sat_slot = next(slot for slot in config.weekly_availability if slot[0] == 5)  # noqa: PLR2004
    assert sat_slot == (5, 11, 19)  # 11:00 to 19:00 = 8 hours


def test_workload_with_blocked_days():
    """Test Workload + Blocked Days combination.  # noqa: D205, D415
    User selects 'High' mode but blocks Monday and Sunday.
    """
    config = Config(
        workload_level="high",
        blocked_days=[DayOfWeek.MONDAY, DayOfWeek.SUNDAY],  # Block 0 and 6
    )

    # Extract day indices from the generated schedule
    scheduled_days = [slot[0] for slot in config.weekly_availability]

    # Assert: Monday (0) and Sunday (6) should NOT be in the schedule
    assert 0 not in scheduled_days
    assert 6 not in scheduled_days  # noqa: PLR2004

    # Assert: Other days (1-5) should be present
    assert 1 in scheduled_days
    assert 5 in scheduled_days  # noqa: PLR2004


def test_conflict_workload_and_manual():
    """Test mutual exclusion logic.  # noqa: D205, D415
    
    If a user selects 'workload_level' AND provides a manual 'weekly_availability',
    it should raise a ValueError.
    """
    with pytest.raises(ValueError, match="Ambiguous Configuration"):
        Config(
            workload_level="low",
            # Manually specified availability list
            weekly_availability=[(0, 9, 17)],
        )


def test_custom_override_workload():
    """Test advanced usage: Tweak based on Workload.
    User selects Medium (Default: Weekday 4h, Weekend 5h),
    but wants to override Weekend to 10h.

    Note: Based on our logic in 'expand_workload' (using setdefault),
    if the user explicitly passes preferred_weekend_minutes, it should override the workload default.
    """
    config = Config(
        workload_level="medium",
        preferred_weekend_minutes=600,  # 10 hours
    )

    # Weekday should remain Medium default (240 mins)
    assert config.preferred_weekday_minutes == 240  # noqa: PLR2004

    # Weekend should be the user defined value (600 mins)
    assert config.preferred_weekend_minutes == 600  # noqa: PLR2004

    # Verify generated schedule: Weekend should be 10h (19:00 - 10h = 09:00)
    sat_slot = next(slot for slot in config.weekly_availability if slot[0] == 5)  # noqa: PLR2004
    assert sat_slot == (5, 9, 19)
