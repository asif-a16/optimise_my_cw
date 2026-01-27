from datetime import datetime, timedelta

from fastapi import status
from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)


# Helper to generate fresh dates
def get_dates():
    start = datetime.now()
    end = start + timedelta(days=5)
    return start.isoformat(), end.isoformat()


def test_valid_schedule_defaults():
    """Test 1: Zero Config (Happy Path).

    User sends NO config. Should use default factory (19-21 weekdays).
    """
    start_str, end_str = get_dates()

    payload = {
        "courseworks": [
            {"name": "Default Task", "module": "DEF101", "start": start_str, "end": end_str, "expected_time": 60},
        ],
        # No 'config' field provided
    }

    response = client.post("/schedule", json=payload)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "DEF101 - Default Task" in data


def test_valid_schedule_preferred_minutes():
    """Test 2: Preferred Minutes (Happy Path).

    User sends 'preferred_weekday_minutes'.
    Model should accept this and generate the schedule internally.
    """
    start_str, end_str = get_dates()

    payload = {
        "courseworks": [
            {"name": "Quick Task", "module": "PREF101", "start": start_str, "end": end_str, "expected_time": 60},
        ],
        "config": {
            # User wants 1 hour (60 mins) per weekday
            "preferred_weekday_minutes": 60,
            # Block Sunday (6)
            "blocked_days": [6],
        },
    }

    response = client.post("/schedule", json=payload)

    # Change status on line once scheduler hooked into endpoint
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "PREF101 - Quick Task" in data


def test_valid_schedule_manual_availability():
    """Test 3: Manual Availability (Happy Path).

    User sends explicit 'weekly_availability' list.
    """
    start_str, end_str = get_dates()

    payload = {
        "courseworks": [
            {"name": "Manual Task", "module": "MAN101", "start": start_str, "end": end_str, "expected_time": 60},
        ],
        "config": {
            # Monday (0): 9am to 5pm (17:00)
            "weekly_availability": [[day, 9, 17] for day in range(7)],
        },
    }

    response = client.post("/schedule", json=payload)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "MAN101 - Manual Task" in data


def test_conflict_config_ambiguity():
    """Test 4: Ambiguous Configuration (Error).

    User sends BOTH 'weekly_availability' AND 'preferred_weekday_minutes'.
    Should fail validation.
    """
    start_str, end_str = get_dates()

    payload = {
        "courseworks": [
            {"name": "Confused Task", "module": "ERR101", "start": start_str, "end": end_str, "expected_time": 60},
        ],
        "config": {
            # ERROR: Cannot provide both!
            "weekly_availability": [[0, 9, 17]],
            "preferred_weekday_minutes": 60,
        },
    }

    response = client.post("/schedule", json=payload)

    # 422 Unprocessable Entity is standard for Pydantic validation errors
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert "Ambiguous Configuration" in response.text


def test_invalid_date_logic():
    """Test 5: Hard Constraint (End < Start)."""
    start = datetime.now()
    end = start - timedelta(days=1)  # Error

    payload = {
        "courseworks": [
            {
                "name": "Time Travel Task",
                "module": "ERR102",
                "start": start.isoformat(),
                "end": end.isoformat(),
                "expected_time": 60,
            },
        ],
    }

    response = client.post("/schedule", json=payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert "End date must be after start date" in response.text


def test_impossible_feasibility():
    """Test 6: Physics Constraint (Needs 100h, has 1h)."""
    start = datetime.now()
    end = start + timedelta(hours=1)

    payload = {
        "courseworks": [
            {
                "name": "Impossible Task",
                "module": "ERR103",
                "start": start.isoformat(),
                "end": end.isoformat(),
                # Needs 100 hours (6000 mins) in a 1 hour window
                "expected_time": 6000,
            },
        ],
    }

    response = client.post("/schedule", json=payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert "impossible" in response.text


def test_invalid_config_blocked_days_limit():
    """Test 7: Blocking all 7 days."""
    start_str, end_str = get_dates()

    payload = {
        "courseworks": [{"name": "Task", "module": "T1", "start": start_str, "end": end_str, "expected_time": 60}],
        "config": {
            # Block 0-6 (Mon-Sun)
            "blocked_days": [0, 1, 2, 3, 4, 5, 6],
        },
    }

    response = client.post("/schedule", json=payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert "All days are blocked" in response.text


def test_invalid_availability_times():
    """Test 8: Invalid Time Logic (Start > End or Out of Bounds)."""
    start_str, end_str = get_dates()

    payload = {
        "courseworks": [{"name": "Task", "module": "T1", "start": start_str, "end": end_str, "expected_time": 60}],
        "config": {
            # Invalid: Start (18) is after End (9)
            "weekly_availability": [[0, 18, 9]],
        },
    }

    response = client.post("/schedule", json=payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    # Matches the error message from your model
    assert "must be before end hour" in response.text
