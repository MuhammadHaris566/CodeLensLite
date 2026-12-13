
from codelens.refactor.rename_refactoring import RenameRefactoring
from codelens.refactor.extract_method import ExtractMethodRefactoring


class RefactoringFactory:
    """Create refactoring strategy objects."""

    @staticmethod
    def create(strategy_name, undo_manager):
        strategies = {
            "rename": RenameRefactoring,
            "extract_method": ExtractMethodRefactoring,
        }

        strategy_class = strategies.get(strategy_name)

        if strategy_class is None:
            raise ValueError(
                f"Unknown refactoring strategy: {strategy_name}"
            )

        return strategy_class(undo_manager)
