from fastapi import status
from fastapi.testclient import TestClient

from src.main import app

client = TestClient(app)


def test_date_format_iso_with_utc_timezone():
    """Test that ISO format with UTC timezone is accepted."""
    payload = {
        "courseworks": [
            {
                "name": "Test Task",
                "module": "TEST101",
                "start": "2026-01-20T10:00:00+00:00",
                "end": "2026-01-25T10:00:00+00:00",
                "expected_time": 120,
            },
        ],
    }
    response = client.post("/schedule", json=payload)
    assert response.status_code == status.HTTP_200_OK


def test_date_format_iso_with_z_suffix():
    """Test that ISO format with Z suffix is accepted."""
    payload = {
        "courseworks": [
            {
                "name": "Test Task",
                "module": "TEST101",
                "start": "2026-01-20T10:00:00Z",
                "end": "2026-01-25T10:00:00Z",
                "expected_time": 120,
            },
        ],
    }
    response = client.post("/schedule", json=payload)
    assert response.status_code == status.HTTP_200_OK


def test_date_format_naive_datetime():
    """Test that naive datetime (no timezone) is accepted and normalized to UTC."""
    payload = {
        "courseworks": [
            {
                "name": "Test Task",
                "module": "TEST101",
                "start": "2026-01-20T10:00:00",
                "end": "2026-01-25T10:00:00",
                "expected_time": 120,
            },
        ],
    }
    response = client.post("/schedule", json=payload)
    assert response.status_code == status.HTTP_200_OK


def test_date_format_iso_date_only():
    """Test that ISO date-only format is accepted."""
    payload = {
        "courseworks": [
            {
                "name": "Test Task",
                "module": "TEST101",
                "start": "2026-01-20",
                "end": "2026-01-25",
                "expected_time": 120,
            },
        ],
    }
    response = client.post("/schedule", json=payload)
    assert response.status_code == status.HTTP_200_OK


def test_date_format_mixed_aware_and_naive():
    """Test that mixing timezone-aware and naive datetimes is handled gracefully.

    This previously caused a TypeError when comparing offset-naive and offset-aware
    datetimes. Now all naive datetimes are normalized to UTC, preventing the error.
    """
    # Mixed: aware start, naive end
    payload1 = {
        "courseworks": [
            {
                "name": "Test Task",
                "module": "TEST101",
                "start": "2026-01-20T10:00:00+00:00",
                "end": "2026-01-25T10:00:00",
                "expected_time": 120,
            },
        ],
    }
    response1 = client.post("/schedule", json=payload1)
    assert response1.status_code == status.HTTP_200_OK

    # Mixed: naive start, aware end
    payload2 = {
        "courseworks": [
            {
                "name": "Test Task",
                "module": "TEST101",
                "start": "2026-01-20T10:00:00",
                "end": "2026-01-25T10:00:00+00:00",
                "expected_time": 120,
            },
        ],
    }
    response2 = client.post("/schedule", json=payload2)
    assert response2.status_code == status.HTTP_200_OK


def test_date_format_custom_timezone_offset():
    """Test that custom timezone offsets are handled correctly."""
    payload = {
        "courseworks": [
            {
                "name": "Test Task",
                "module": "TEST101",
                "start": "2026-01-20T10:00:00+05:30",
                "end": "2026-01-25T10:00:00+05:30",
                "expected_time": 120,
            },
        ],
    }
    response = client.post("/schedule", json=payload)
    assert response.status_code == status.HTTP_200_OK


def test_date_format_invalid_us_format():
    """Test that US date format (MM/DD/YYYY) is rejected with 422."""
    payload = {
        "courseworks": [
            {
                "name": "Test Task",
                "module": "TEST101",
                "start": "01/20/2026",
                "end": "01/25/2026",
                "expected_time": 120,
            },
        ],
    }
    response = client.post("/schedule", json=payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_date_format_invalid_uk_format():
    """Test that UK date format (DD/MM/YYYY) is rejected with 422."""
    payload = {
        "courseworks": [
            {
                "name": "Test Task",
                "module": "TEST101",
                "start": "20/01/2026",
                "end": "25/01/2026",
                "expected_time": 120,
            },
        ],
    }
    response = client.post("/schedule", json=payload)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_date_format_graph_endpoint():
    """Test that the graph endpoint also handles mixed timezones correctly."""
    payload = {
        "courseworks": [
            {
                "name": "Test Task",
                "module": "TEST101",
                "start": "2026-01-20T10:00:00",
                "end": "2026-01-25T10:00:00+00:00",
                "expected_time": 120,
            },
        ],
    }
    response = client.post("/schedule/png", json=payload)
    assert response.status_code == status.HTTP_200_OK
    assert response.headers["content-type"] == "image/png"
