def test_emarking_exercises_to_coursework():
    import importlib
    import json
    from pathlib import Path

    from src.adapters import scientia

    # json file has example output from route /me/<year>/exercises
    data_path = Path(__file__).parent / "scientia.json"
    data_text = data_path.read_text(encoding="utf-8")

    func = getattr(scientia, "exercises_to_courseworks", None)
    assert callable(func), "No callable conversion function 'exercises_to_courseworks' found in src.adapters.scientia"

    result = func(data_text)
    assert result is not None
    print(result)
