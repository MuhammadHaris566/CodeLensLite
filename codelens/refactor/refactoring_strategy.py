
from abc import ABC, abstractmethod


class RefactoringStrategy(ABC):
    """Common interface for refactoring strategies."""

    @abstractmethod
    def execute(self, *args, **kwargs):
        """Execute a refactoring operation."""
        raise NotImplementedError
