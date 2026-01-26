import logging
from typing import NamedTuple

from pydantic import BaseModel

from exceptions import WorkloadException
from models import Coursework, Module
from validator import Validator

# Configure a module-level logger
logger = logging.getLogger(__name__)


class Persona(BaseModel):
    """A persona representing a student profile for scheduling purposes."""
    name: str
    selected_modules: list[Module]
    daily_limit_minutes: int = 360  # Default to 6 hours


class ImpactReport(NamedTuple):
    """Report on the feasibility of adding a new module to a student's curriculum."""
    is_feasible: bool
    message: str
    conflict_days: list[str]


class Teacher:
    """Represents a Teacher or Professor entity capable of creating modules
    and validating curriculum feasibility against student workload constraints.
    """

    def __init__(self, name: str) -> None:
        """Initialize the Teacher.

        Args:
            name (str): The name of the teacher.
        """
        self.name = name

    def create_module(self, module_code: str, coursework_list: list[Coursework]) -> Module:
        """Factory method to create a new Module object with associated coursework.

        Args:
            module_code (str): The unique code/name of the module (e.g., "CS101").
            coursework_list (list[Coursework]): A list of Coursework objects for this module.

        Returns:
            Module: The instantiated Module object.
        """
        # G004: Use lazy % formatting instead of f-string for logging
        logger.debug(
            "Teacher %s is creating module '%s' with %d items.",
            self.name, module_code, len(coursework_list),
        )
        return Module(name=module_code, courseworks=coursework_list)

    def analyze_impact(self, new_module: Module, persona: "Persona") -> ImpactReport:
        """Analyzes the impact of adding a new module to a student's curriculum
        using a full-scan validation approach.

        Args:
            new_module (Module): The module the teacher intends to add.
            persona (Persona): The student profile for whom the analysis is performed.

        Returns:
            ImpactReport: A report detailing the feasibility and any conflicts found.
        """
        # G004: Use lazy % formatting
        logger.info(
            "Teacher %s is analyzing impact for module '%s' on student '%s'.",
            self.name, new_module.name, persona.name,
        )

        # RUF005: Use list unpacking instead of concatenation
        test_combination = [*persona.selected_modules, new_module]

        try:
            # Use the Validator to check for workload conflicts
            # This will now run a full scan and only raise an exception if conflicts exist
            Validator.check_conflict(test_combination, daily_limit_minutes=persona.daily_limit_minutes)

            return ImpactReport(
                is_feasible=True,
                message=f"No conflicts detected for persona: {persona.name}",
                conflict_days=[],
            )

        except WorkloadException as e:
            # Extract full conflict data from the exception
            # Fallback to an empty dict if the attribute doesn't exist (backward compatibility)
            details = getattr(e, "conflict_details", {})

            # SIM118: Use `key in dict` instead of `key in dict.keys()`
            conflict_dates_str = [str(day) for day in details]

            # Construct a detailed message
            detailed_msg = f"Found {len(conflict_dates_str)} conflict days."

            # (Optional) Analyze details to find the worst day
            if details:
                worst_day = max(details, key=lambda d: details[d]["total_hours"])
                worst_load = details[worst_day]["total_hours"]
                detailed_msg += f" Worst day is {worst_day} ({worst_load:.1f} hours)."

            return ImpactReport(
                is_feasible=False,
                message=detailed_msg,
                conflict_days=conflict_dates_str,
            )

        except Exception as e:
            # G201: Use .exception() instead of .error(..., exc_info=True)
            # G004: Lazy formatting
            logger.exception("Unexpected error during impact analysis: %s", e)
            return ImpactReport(
                is_feasible=False,
                message="System error during analysis",
                conflict_days=[],
            )

    def try_add_coursework(self, module: Module, new_coursework: Coursework, persona: Persona) -> ImpactReport:
        """Step 1: THE CHECK.

        Attempts to simulate adding coursework to an existing module.
        Does NOT actually modify the module yet.
        """
        # G004: Lazy formatting
        logger.info(
            "Teacher %s is previewing adding '%s' to '%s'",
            self.name, new_coursework.name, module.name,
        )

        # 1. Create a temporary copy of the module's coursework list + the new one
        # We simulate the workload of the student IF they had this new task
        simulated_modules = []

        # We need to construct the list of modules the student has,
        # but replace the specific module being modified with a temporary version containing the new task.
        for m in persona.selected_modules:
            if m.name == module.name:
                # Create a temporary module object for validation only
                # RUF005: Use list unpacking
                temp_module = Module(
                    name=m.name,
                    courseworks=[*m.courseworks, new_coursework],
                )
                simulated_modules.append(temp_module)
            else:
                simulated_modules.append(m)

        # 2. Run the Validator on this simulated future state
        try:
            Validator.check_conflict(simulated_modules, daily_limit_minutes=persona.daily_limit_minutes)
            return ImpactReport(
                is_feasible=True,
                message="Safe to add.",
                conflict_days=[],
            )
        except WorkloadException as e:
            details = getattr(e, "conflict_details", {})
            # SIM118: Remove .keys()
            conflict_dates = [str(d) for d in details]
            return ImpactReport(
                is_feasible=False,
                message=str(e),
                conflict_days=conflict_dates,
            )

    def force_add_coursework(self, module: Module, new_coursework: Coursework) -> None:
        """Step 2: THE ACTION.

        Actually adds the coursework to the module.
        This is called if the check passes OR if the user clicks 'Ignore Warning'.
        """
        module.add_coursework(new_coursework)
        # G004: Lazy formatting
        logger.info(
            "Successfully added '%s' to module '%s'.",
            new_coursework.name, module.name,
        )
