
import ast
import pytest

from codelens.refactor.extract_method import ExtractMethodRefactoring


def test_extract_method_from_function(tmp_path):
    file_path = tmp_path / "sample.py"
    file_path.write_text(
        "def calculate(a, b):\n"
        "    total = a + b\n"
        "    doubled = total * 2\n"
        "    return doubled\n",
        encoding="utf-8",
    )

    refactoring = ExtractMethodRefactoring()
    result = refactoring.extract_method(
        file_path,
        "calculate",
        2,
        3,
        "calculate_total",
    )

    updated = file_path.read_text(encoding="utf-8")

    assert "calculate_total(a, b)" in updated
    assert "def calculate_total(a, b):" in updated
    assert result["success"] is True
    ast.parse(updated)


def test_extract_method_from_class(tmp_path):
    file_path = tmp_path / "sample.py"
    file_path.write_text(
        "class Calculator:\n"
        "    def calculate(self, a, b):\n"
        "        total = a + b\n"
        "        doubled = total * 2\n"
        "        return doubled\n",
        encoding="utf-8",
    )

    refactoring = ExtractMethodRefactoring()
    result = refactoring.extract_method(
        file_path,
        "calculate",
        3,
        4,
        "calculate_total",
    )

    updated = file_path.read_text(encoding="utf-8")

    assert "self.calculate_total(a, b)" in updated
    assert "def calculate_total(self, a, b):" in updated
    assert result["success"] is True
    ast.parse(updated)


def test_extract_method_rejects_missing_function(tmp_path):
    file_path = tmp_path / "sample.py"
    file_path.write_text("value = 10\n", encoding="utf-8")

    refactoring = ExtractMethodRefactoring()

    with pytest.raises(ValueError):
        refactoring.extract_method(
            file_path, "missing", 1, 1, "helper"
        )


def test_extract_method_rejects_invalid_line_range(tmp_path):
    file_path = tmp_path / "sample.py"
    file_path.write_text(
        "def calculate():\n"
        "    value = 10\n"
        "    return value\n",
        encoding="utf-8",
    )

    refactoring = ExtractMethodRefactoring()

    with pytest.raises(ValueError):
        refactoring.extract_method(
            file_path, "calculate", 0, 1, "helper"
        )


def test_extract_method_rejects_return_statement(tmp_path):
    file_path = tmp_path / "sample.py"
    file_path.write_text(
        "def calculate():\n"
        "    value = 10\n"
        "    return value\n",
        encoding="utf-8",
    )

    refactoring = ExtractMethodRefactoring()

    with pytest.raises(ValueError):
        refactoring.extract_method(
            file_path, "calculate", 3, 3, "helper"
        )


def test_extract_method_rejects_missing_file(tmp_path):
    refactoring = ExtractMethodRefactoring()

    with pytest.raises(FileNotFoundError):
        refactoring.extract_method(
            tmp_path / "missing.py", "calculate", 1, 1, "helper"
        )
