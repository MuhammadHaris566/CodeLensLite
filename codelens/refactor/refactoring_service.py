
from codelens.refactor.undo_manager import UndoManager
from codelens.refactor.rename_refactoring import RenameRefactoring
from codelens.refactor.extract_method import ExtractMethodRefactoring
from codelens.refactor.refactoring_metrics import RefactoringMetrics
from codelens.refactor.refactoring_factory import RefactoringFactory


class RefactoringService:
    """Coordinate refactoring strategies, undo, and metric comparisons."""

    def __init__(self):
        self.undo_manager = UndoManager()
        self.metrics = RefactoringMetrics()

        self.strategies = {
            "rename": RefactoringFactory.create(
                "rename", self.undo_manager
            ),
            "extract_method": RefactoringFactory.create(
                "extract_method", self.undo_manager
            ),
        }

    def _execute(self, strategy_name, file_path, *args):
        strategy = self.strategies[strategy_name]

        before = self.metrics.calculate_file_metrics(file_path)

        result = strategy.execute(file_path, *args)

        after = self.metrics.calculate_file_metrics(file_path)

        result["metrics_comparison"] = self.metrics.compare(
            before, after
        )

        return result

    def rename(self, file_path, old_name, new_name):
        return self._execute(
            "rename", file_path, old_name, new_name
        )

    def extract_method(
        self,
        file_path,
        function_name,
        start_line,
        end_line,
        new_method_name,
    ):
        return self._execute(
            "extract_method",
            file_path,
            function_name,
            start_line,
            end_line,
            new_method_name,
        )

    def undo(self):
        return self.undo_manager.undo()
