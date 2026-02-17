from src.data.models.scheduler import Coursework, Module


class ModuleRepository:
    """Acts as a storage system (in-memory database) for all modules."""

    def __init__(self) -> None:
        """Initialize an empty module repository."""
        # Key: module code (str), Value: Module object
        self._storage: dict[str, Module] = {}

    def add_module(self, module: Module) -> None:
        """Saves a new module to the system."""
        self._storage[module.name] = module

    def get_module(self, module_name: str) -> Module | None:
        """Retrieves a module by name."""
        return self._storage.get(module_name)

    def get_all_modules(self) -> list[Module]:
        """Returns a list of all stored modules."""
        return list(self._storage.values())

    def populate_dummy_data(self) -> None:
        """Populates the repository with initial mock data.

        In a real production environment, this would come from a database.
        """
        # Module 1: Deep Learning
        dl = Module(name="Deep Learning", module_code="COMP70001")
        dl.courseworks = [
            Coursework(
                name="Lab 1: Neural Networks",
                module="Deep Learning",
                expected_time=120,
                start="2026-01-28T09:00:00",
                end="2026-01-30T17:00:00",
            ),
            Coursework(
                name="Generative Model",
                module="Deep Learning",
                expected_time=16 * 60,
                start="2026-02-01T09:00:00",
                end="2026-02-27T17:00:00",
            ),
        ]
        self.add_module(dl)

        # Module 2: Robotics
        robotics = Module(name="Robotics", module_code="COMP70002")
        robotics.courseworks = [
            Coursework(
                name="Robot Motion",
                module="Robotics",
                expected_time=180,
                start="2026-01-29T10:00:00",
                end="2026-02-05T17:00:00",
            ),
            Coursework(
                name="Path Planning",
                module="Robotics",
                expected_time=5 * 60,
                start="2026-02-06T09:00:00",
                end="2026-02-20T17:00:00",
            ),
        ]
        self.add_module(robotics)

        # Module 3: Computer Vision
        cv = Module(name="Computer Vision", module_code="COMP70003")
        cv.courseworks = [
            Coursework(
                name="Image Filtering Quiz",
                module="Computer Vision",
                expected_time=20 * 60,
                start="2026-01-30T10:00:00",
                end="2026-02-20T12:00:00",
            ),
        ]
        self.add_module(cv)
