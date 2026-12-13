
from codelens.refactor.refactoring_metrics import RefactoringMetrics


def test_calculate_file_metrics(tmp_path):
    file_path = tmp_path / "sample.py"

    file_path.write_text(
        "def calculate(a, b):\n"
        "    return a + b\n",
        encoding="utf-8",
    )

    metrics = RefactoringMetrics()
    result = metrics.calculate_file_metrics(file_path)

    assert result["loc"] == 2
    assert result["methods"] == 0
    assert result["classes"] == 0
    assert len(result["cyclomatic_complexity"]) == 1


def test_compare_before_and_after_metrics():
    metrics = RefactoringMetrics()

    before = {
        "loc": 20,
        "classes": 2,
        "methods": 5,
        "coupling": 3,
        "cyclomatic_complexity": {"function_a": 4, "function_b": 6},
        "module_coupling": {},
    }

    after = {
        "loc": 22,
        "classes": 2,
        "methods": 6,
        "coupling": 2,
        "cyclomatic_complexity": {"function_a": 2, "function_b": 3},
        "module_coupling": {},
    }

    result = metrics.compare(before, after)

    assert result["changes"]["loc"] == 2
    assert result["changes"]["classes"] == 0
    assert result["changes"]["methods"] == 1
    assert result["changes"]["coupling"] == -1
    assert result["changes"]["average_complexity_before"] == 5
    assert result["changes"]["average_complexity_after"] == 2.5


def test_average_complexity_with_no_functions():
    metrics = RefactoringMetrics()

    assert metrics._average_complexity({}) == 0
