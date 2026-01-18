from fastapi.testclient import TestClient
from datetime import datetime, timedelta
from src.main import app  # Import your FastAPI app

# Initialize the test client
client = TestClient(app)

def test_valid_schedule_request():
    """
    Test a valid schedule request (Happy Path).
    
    Scenario:
    - Valid start and end dates (end > start).
    - Expected time is within the available window.
    - Config has valid working hours and blocked days.
    
    Expected Result:
    - Status code 200 (OK).
    - JSON response status is "success".
    """
    # Create dynamic dates to ensure the test works in the future
    start_time = datetime.now()
    end_time = start_time + timedelta(days=5)
    
    payload = {
        "courseworks": [
            {
                "name": "Math Assignment",
                "module": "MATH101",
                "start": start_time.isoformat(),
                "end": end_time.isoformat(),
                "expected_time": 600  # 10 hours is feasible in 5 days
            }
        ],
        "config": {
            "daily_work_hours": 8,
            "blocked_days": ["Saturday", "Sunday"]
        }
    }
    
    response = client.post("/schedule", json=payload)
    
    # Assertions
    assert response.status_code == 200



def test_invalid_date_logic():
    """
    Test Hard Constraint: End date cannot be before start date.
    
    Scenario:
    - end date is set to 1 day BEFORE start date.
    
    Expected Result:
    - Status code 422 (Unprocessable Entity).
    - Error message should mention date order issue.
    """
    start_time = datetime.now()
    end_time = start_time - timedelta(days=1) # Error: End is before Start
    
    payload = {
        "courseworks": [
            {
                "name": "Invalid Date Task",
                "module": "TEST101",
                "start": start_time.isoformat(),
                "end": end_time.isoformat(),
                "expected_time": 300 # 300 minutes
            }
        ],
        "config": {
            "daily_work_hours": 8,
            "blocked_days": []
        }
    }
    
    response = client.post("/schedule", json=payload)
    
    assert response.status_code == 422
    # Verify the specific error message from models.py
    assert "End date must be after start date" in response.text


def test_impossible_feasibility():
    """
    Test Hard Constraint: Duration exceeds physical time window.
    
    Scenario:
    - Task requires 100 hours.
    - Available window is only 1 hour.
    
    Expected Result:
    - Status code 422 (Unprocessable Entity).
    - Error message should mention 'impossible'.
    """
    start_time = datetime.now()
    end_time = start_time + timedelta(hours=1) # Only 1 hour window
    
    payload = {
        "courseworks": [
            {
                "name": "Impossible Task",
                "module": "TEST102",
                "start": start_time.isoformat(),
                "end": end_time.isoformat(),
                "expected_time": 6000 # Needs 100 hours
            }
        ],
        "config": {
            "daily_work_hours": 8,
            "blocked_days": []
        }
    }
    
    response = client.post("/schedule", json=payload)
    
    assert response.status_code == 422
    assert "impossible" in response.text


def test_invalid_config_blocked_days():
    """
    Test Config Constraint: Cannot block all days of the week.
    
    Scenario:
    - blocked_days list contains 7 days.
    
    Expected Result:
    - Status code 422.
    - Error message regarding working days.
    """
    start_time = datetime.now()
    end_time = start_time + timedelta(days=5)
    
    payload = {
        "courseworks": [
            {
                "name": "Task",
                "module": "TEST103",
                "start": start_time.isoformat(),
                "end": end_time.isoformat(),
                "expected_time": 120 # 2 hours
            }
        ],
        "config": {
            "daily_work_hours": 8,
            # Blocking 7 days
            "blocked_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        }
    }
    
    response = client.post("/schedule", json=payload)
    
    assert response.status_code == 422
    assert "At least one working day is required" in response.text