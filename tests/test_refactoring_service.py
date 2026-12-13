
from codelens.refactor.refactoring_service import RefactoringService


def test_service_rename_with_metrics_and_undo(tmp_path):
    file_path = tmp_path / "sample.py"

    original = (
        "def calculate():\n"
        "    value = 10\n"
        "    print(value)\n"
    )

    file_path.write_text(original, encoding="utf-8")

    service = RefactoringService()

    result = service.rename(
        file_path,
        "value",
        "number",
    )

    updated = file_path.read_text(encoding="utf-8")

    assert "number" in updated
    assert result["success"] is True
    assert "metrics_comparison" in result
    assert result["metrics_comparison"]["before"]["loc"] == 3
    assert result["metrics_comparison"]["after"]["loc"] == 3

    undo_result = service.undo()

    assert undo_result["success"] is True
    assert file_path.read_text(encoding="utf-8") == original


def test_service_extract_method_with_metrics_and_undo(tmp_path):
    file_path = tmp_path / "sample.py"

    original = (
        "def calculate(a, b):\n"
        "    total = a + b\n"
        "    print(total)\n"
        "    return total\n"
    )

    file_path.write_text(original, encoding="utf-8")

    service = RefactoringService()

    result = service.extract_method(
        file_path,
        "calculate",
        2,
        3,
        "calculate_total",
    )

    updated = file_path.read_text(encoding="utf-8")

    assert "def calculate_total" in updated
    assert result["success"] is True
    assert "metrics_comparison" in result

    undo_result = service.undo()

    assert undo_result["success"] is True
    assert file_path.read_text(encoding="utf-8") == original
