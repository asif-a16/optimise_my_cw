import os
import sys
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

# Ensure src module is visible to tests
sys.path.append(os.path.join(os.path.dirname(__file__), "../src"))  # noqa: PTH118, PTH120

from src.core.models import Coursework
from src.services.teacher import Persona, Teacher

from src.data.repository import ModuleRepository


@pytest.fixture
def env():
    """Sets up the test environment with repo, teacher, modules, and personas."""
    repo = ModuleRepository()
    teacher = Teacher("Prof. Alan Turing")

    # Create & Save Modules
    dl_module = teacher.create_module("Deep Learning", [])
    robotics_module = teacher.create_module("Robotics", [])
    repo.add_module(dl_module)
    repo.add_module(robotics_module)

    # Persona: Grinder (High Capacity)
    persona_grinder = Persona(
        name="The Grinder",
        selected_modules=[dl_module, robotics_module],
        daily_limit_minutes=600,
    )

    # Persona: Busy (Low Capacity)
    persona_busy = Persona(
        name="Busy Student",
        selected_modules=[dl_module, robotics_module],
        daily_limit_minutes=120,
    )

    return SimpleNamespace(
        repo=repo,
        teacher=teacher,
        dl_module=dl_module,
        robotics_module=robotics_module,
        persona_grinder=persona_grinder,
        persona_busy=persona_busy,
    )


def test_add_coursework_no_conflict(env):  # noqa: ANN001
    """Scenario 1: High capacity student should not have conflicts."""
    new_cw = Coursework(
        name="DL Lab 1",
        module="Deep Learning",
        start=datetime(year=2023, month=11, day=1, hour=9, minute=0, tzinfo=UTC),
        end=datetime(year=2023, month=11, day=1, hour=15, minute=0, tzinfo=UTC),
        expected_time=180,
    )

    report = env.teacher.try_add_coursework(
        env.dl_module,
        new_cw,
        env.persona_grinder,
    )
    assert report.is_feasible is True
    assert len(report.conflict_days) == 0


def test_add_coursework_conflict_warning(env):  # noqa: ANN001
    """Scenario 2: Low capacity student should trigger conflict warning."""
    new_cw = Coursework(
        name="DL Lab 1",
        module="Deep Learning",
        start=datetime(year=2023, month=11, day=1, hour=9, minute=0, tzinfo=UTC),
        end=datetime(year=2023, month=11, day=1, hour=15, minute=0, tzinfo=UTC),
        expected_time=180,
    )

    report = env.teacher.try_add_coursework(
        env.dl_module,
        new_cw,
        env.persona_busy,
    )
    assert report.is_feasible is False
    assert "2023-11-01" in report.conflict_days


def test_force_add_coursework(env):  # noqa: ANN001
    """Scenario 3: Force add should update repository despite conflicts."""
    # 300 mins work > 120 mins limit
    new_cw = Coursework(
        name="Impossible Exam",
        module="Robotics",
        start=datetime(year=2023, month=11, day=5, hour=9, minute=0, tzinfo=UTC),
        end=datetime(year=2023, month=11, day=5, hour=15, minute=0, tzinfo=UTC),
        expected_time=300,
    )

    # Check
    report = env.teacher.try_add_coursework(
        env.robotics_module,
        new_cw,
        env.persona_busy,
    )
    assert report.is_feasible is False

    # Act
    env.teacher.force_add_coursework(env.robotics_module, new_cw)

    # Verify
    updated_module = env.repo.get_module("Robotics")
    assert len(updated_module.courseworks) == 1
    assert updated_module.courseworks[0].name == "Impossible Exam"


def test_cumulative_load_conflict(env):  # noqa: ANN001
    """Scenario 4: Multiple modules on same day should sum up."""
    # 1. Add Robotics task (100 mins)
    cw1 = Coursework(
        name="Robotics Quiz",
        module="Robotics",
        start=datetime(year=2023, month=12, day=1, hour=9, minute=0, tzinfo=UTC),
        end=datetime(year=2023, month=12, day=1, hour=12, minute=0, tzinfo=UTC),
        expected_time=100,
    )
    env.teacher.force_add_coursework(env.robotics_module, cw1)

    # 2. Prepare DL task (100 mins)
    cw2 = Coursework(
        name="DL Quiz",
        module="Deep Learning",
        start=datetime(year=2023, month=12, day=1, hour=14, minute=0, tzinfo=UTC),
        end=datetime(year=2023, month=12, day=1, hour=17, minute=0, tzinfo=UTC),
        expected_time=100,
    )

    # 3. Test against limit of 150 (Total 200 > 150)
    persona_avg = Persona(
        name="Avg Joe",
        selected_modules=[env.dl_module, env.robotics_module],
        daily_limit_minutes=150,
    )

    report = env.teacher.try_add_coursework(
        env.dl_module,
        cw2,
        persona_avg,
    )
    assert report.is_feasible is False
    assert "2023-12-01" in report.conflict_days
