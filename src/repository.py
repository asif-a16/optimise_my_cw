from src.models import Module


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
