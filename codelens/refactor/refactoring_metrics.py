
import os
from pathlib import Path

from codelens.analyzer.metrics_calculator import MetricsCalculator
from codelens.parser.project_parser import ProjectParser


class RefactoringMetrics:
    """Compare code quality metrics before and after refactoring."""

    def __init__(self):
        self.metrics_calculator = MetricsCalculator()
        self.parser = ProjectParser()

    def calculate_file_metrics(self, file_path):
        """Calculate metrics for the repository containing a Python file."""

        file_path = Path(file_path).resolve()

        if not file_path.is_file():
            raise FileNotFoundError(f"File not found: {file_path}")

        repository_path = file_path.parent
        project_data = self.parser.parse_project(repository_path)

        original_directory = os.getcwd()

        try:
            os.chdir(repository_path)
            return self.metrics_calculator.calculate(project_data)
        finally:
            os.chdir(original_directory)

    def compare(self, before_metrics, after_metrics):
        """Compare metrics before and after refactoring."""

        return {
            "before": before_metrics,
            "after": after_metrics,
            "changes": {
                "loc": after_metrics["loc"] - before_metrics["loc"],
                "classes": (
                    after_metrics["classes"] - before_metrics["classes"]
                ),
                "methods": (
                    after_metrics["methods"] - before_metrics["methods"]
                ),
                "coupling": (
                    after_metrics["coupling"] - before_metrics["coupling"]
                ),
                "average_complexity_before": self._average_complexity(
                    before_metrics["cyclomatic_complexity"]
                ),
                "average_complexity_after": self._average_complexity(
                    after_metrics["cyclomatic_complexity"]
                ),
            },
        }

    @staticmethod
    def _average_complexity(complexities):
        """Calculate average cyclomatic complexity."""

        if not complexities:
            return 0

        return round(sum(complexities.values()) / len(complexities), 2)
