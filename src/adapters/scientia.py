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
    encoded_json = json.loads(json_string)
    # The API may return either a list of exercises or a dict wrapping the list.
    if isinstance(encoded_json, dict):
        if "exercises" in encoded_json:
            exercises = encoded_json["exercises"]
        elif "results" in encoded_json:
            exercises = encoded_json["results"]
        else:
            # single exercise object
            exercises = [encoded_json]
    elif isinstance(encoded_json, list):
        exercises = encoded_json
    else:
        exercises = []

    courseworks = []
    for exercise in encoded_json:
        courseworks.append(
            Coursework(
                name=exercise["title"],
                module=exercise["module_code"],
                start=exercise["start"],
                end=exercise["end"],
                expected_time=exercise["expected_hours"] * 60,
            )
        )

    return courseworks
