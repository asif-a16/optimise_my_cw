import json

from src.models import Coursework


def exercises_to_courseworks(json_string: str):
    """
    Takes a string of json response from emarking /me/<year>/exercises
    and returns the list of Courseworks in the model type for the core API

    Args:
        json_string: A string representing the JSON response from emarking /me/<year>/exercises.

    Returns:
        List of Courseworks to be used in the scheduler algorithm
    """
    
    # prevent api crashes due to invalid json
    try:
        encoded_json = json.loads(json_string)
    except json.JSONDecodeError as e:
        print(f"Error decoding JSON: {e}")
        return []

        
    # The API may return either a list of exercises or a dict wrapping the list.
    if isinstance(encoded_json, dict):
        if "exercises" in encoded_json:
            exercises = encoded_json["exercises"]
        elif "results" in encoded_json:
            exercises = encoded_json["results"]
        else:
            #if dict is empty then no data
            if not encoded_json:
                exercises = []
            else:
                # single exercise object
                exercises = [encoded_json]
    elif isinstance(encoded_json, list):
        exercises = encoded_json
    else:
        exercises = []

    courseworks = []
    for exercise in exercises:
        try:
            title = exercise.get("title", "Untitled Coursework")
            module = exercise.get("module_code", "Unknown Module")
            start = exercise.get("start")
            end = exercise.get("end")
            
            #set defult hour to 0 if missing and convert to fload
            expected_hours = exercise.get("expected_hours", 0)
            
            courseworks.append(
                Coursework(
                    name=title,
                    module=module,
                    start=start,
                    end=end,
                    expected_time=int(float(expected_hours) * 60)  # convert hours to minutes
                )
            )
            
        except (ValueError, TypeError) as e:
            print(f"Skipping invalid exercise data: {e}")
            continue

    return courseworks


# ================================================================
# Main method for local testing
# ================================================================
if __name__ == "__main__":
    print(">>> Running local tests...")

    # Scenario A: API returns a Dictionary Wrapper (Standard case)
    # e.g. {"exercises": [...]}
    json_response_wrapped = json.dumps({
        "exercises": [
            {
                "title": "Lab 1: Python Basics",
                "module_code": "CO500",
                "start": "2025-10-01T09:00:00",
                "end": "2025-10-08T17:00:00",
                "expected_hours": 2.5 
            },
            {
                "title": "Coursework 1",
                "module_code": "CO501",
                "start": "2025-11-01T09:00:00",
                "end": "2025-11-15T17:00:00",
                "expected_hours": 10
            }
        ]
    })

    # Scenario B: API returns a List directly (Compatibility case)
    # e.g. [...]
    json_response_list = json.dumps([
        {
            "title": "Quick Quiz",
            "module_code": "CO502",
            "start": "2025-12-01T10:00:00",
            "end": "2025-12-01T11:00:00",
            "expected_hours": "1" 
        }
    ])

    # Scenario C: Empty or Invalid Data (Edge cases)
    json_response_empty = "{}"

    # Execution & Verification
    print("\n--- Test Case A (Dict Wrapper) ---")
    results_a = exercises_to_courseworks(json_response_wrapped)
    for cw in results_a:
        print(cw)

    print("\n--- Test Case B (List Direct) ---")
    results_b = exercises_to_courseworks(json_response_list)
    for cw in results_b:
        print(cw)

    print("\n--- Test Case C (Empty Input) ---")
    results_c = exercises_to_courseworks(json_response_empty)
    print(f"Result: {results_c}") # Should be []

    print("\n>>> Tests completed successfully!")