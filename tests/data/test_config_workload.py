import pytest

from src.data.models.scheduler import Config
from src.util.datetime_helpers import DayOfWeek, WeeklyInterval


def test_workload_low_preset():
    """Test Low mode (approx. 2 hours/day).

    Logic: Weekday 120mins, Weekend 120mins.
    Weekday End at 22:00 -> Start 20:00 (20-22)
    Weekend End at 19:00 -> Start 17:00 (17-19)
    """
    config = Config(workload_level="low")

    # 1. Verify fields are correctly populated (via expand_workload validator)
    assert config.preferred_weekday_minutes == 120
    assert config.preferred_weekend_minutes == 120

    # 2. Verify generated weekly_availability
    # Check Monday (Day 0)
    mon_slots = [slot for slot in config.weekly_availability if slot.day_of_week == 0]
    assert len(mon_slots) == 1
    assert mon_slots[0].start_hour == 20
    assert mon_slots[0].end_hour == 22

    # Check Saturday (Day 5)
    sat_slots = [slot for slot in config.weekly_availability if slot.day_of_week == 5]
    assert sat_slots[0].start_hour == 17
    assert sat_slots[0].end_hour == 19


def test_workload_high_preset():
    """Test High mode.

    Logic: Weekday 360mins (6h), Weekend 480mins (8h).
    Weekday End 22:00 -> Start 16:00
    Weekend End 19:00 -> Start 11:00
    """
    config = Config(workload_level="high")

    assert config.preferred_weekday_minutes == 360
    assert config.preferred_weekend_minutes == 480

    # Verify Monday (Day 0)
    mon_slot = next(slot for slot in config.weekly_availability if slot.day_of_week == 0)
    assert mon_slot == WeeklyInterval(0, 16, 22)  # 16:00 to 22:00 = 6 hours

    # Verify Saturday (Day 5)
    sat_slot = next(slot for slot in config.weekly_availability if slot.day_of_week == 5)
    assert sat_slot == WeeklyInterval(5, 11, 19)  # 11:00 to 19:00 = 8 hours


def test_workload_with_blocked_days():
    """Test Workload + Blocked Days combination.

    User selects 'High' mode but blocks Monday and Sunday.
    """
    config = Config(
        workload_level="high",
        blocked_days=[DayOfWeek.MONDAY, DayOfWeek.SUNDAY],  # Block 0 and 6
    )

    # Extract day indices from the generated schedule
    scheduled_days = [slot.day_of_week for slot in config.weekly_availability]

    # Assert: Monday (0) and Sunday (6) should NOT be in the schedule
    assert 0 not in scheduled_days
    assert 6 not in scheduled_days

    # Assert: Other days (1-5) should be present
    assert 1 in scheduled_days
    assert 5 in scheduled_days


def test_conflict_workload_and_manual():
    """Test mutual exclusion logic.

    If a user selects 'workload_level' AND provides a manual 'weekly_availability',
    it should raise a ValueError.
    """
    with pytest.raises(ValueError, match="Ambiguous Configuration"):
        Config(
            workload_level="low",
            # Manually specified availability list
            weekly_availability=[WeeklyInterval(0, 9, 17)],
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
    assert config.preferred_weekday_minutes == 240

    # Weekend should be the user defined value (600 mins)
    assert config.preferred_weekend_minutes == 600

    # Verify generated schedule: Weekend should be 10h (19:00 - 10h = 09:00)
    sat_slot = next(slot for slot in config.weekly_availability if slot.day_of_week == 5)
    assert sat_slot == WeeklyInterval(5, 9, 19)
