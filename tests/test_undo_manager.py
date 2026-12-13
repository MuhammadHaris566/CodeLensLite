
import pytest

from codelens.refactor.undo_manager import UndoManager
from codelens.refactor.rename_refactoring import RenameRefactoring
from codelens.refactor.extract_method import ExtractMethodRefactoring


def test_undo_rename(tmp_path):
    file_path = tmp_path / "sample.py"
    original = "value = 10\nprint(value)\n"
    file_path.write_text(original, encoding="utf-8")

    undo_manager = UndoManager()
    refactoring = RenameRefactoring(undo_manager)

    refactoring.rename_symbol(file_path, "value", "number")

    assert "number" in file_path.read_text(encoding="utf-8")
    assert undo_manager.can_undo()

    result = undo_manager.undo()

    assert file_path.read_text(encoding="utf-8") == original
    assert result["operation"] == "Rename"
    assert result["success"] is True
    assert not undo_manager.can_undo()


def test_undo_extract_method(tmp_path):
    file_path = tmp_path / "sample.py"
    original = (
        "def calculate(a, b):\n"
        "    total = a + b\n"
        "    print(total)\n"
        "    return total\n"
    )
    file_path.write_text(original, encoding="utf-8")

    undo_manager = UndoManager()
    refactoring = ExtractMethodRefactoring(undo_manager)

    refactoring.extract_method(
        file_path,
        "calculate",
        2,
        3,
        "calculate_total",
    )

    assert "def calculate_total" in file_path.read_text(encoding="utf-8")

    result = undo_manager.undo()

    assert file_path.read_text(encoding="utf-8") == original
    assert result["operation"] == "Extract Method"
    assert result["success"] is True


def test_undo_operations_in_reverse_order(tmp_path):
    file_path = tmp_path / "sample.py"
    original = "value = 10\nprint(value)\n"
    file_path.write_text(original, encoding="utf-8")

    undo_manager = UndoManager()
    refactoring = RenameRefactoring(undo_manager)

    refactoring.rename_symbol(file_path, "value", "number")
    refactoring.rename_symbol(file_path, "number", "amount")

    assert "amount" in file_path.read_text(encoding="utf-8")

    undo_manager.undo()
    assert "number" in file_path.read_text(encoding="utf-8")

    undo_manager.undo()
    assert file_path.read_text(encoding="utf-8") == original


def test_undo_without_history_raises_error():
    undo_manager = UndoManager()

    with pytest.raises(ValueError, match="no refactoring"):
        undo_manager.undo()
