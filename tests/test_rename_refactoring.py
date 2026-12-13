
import pytest

from codelens.refactor.rename_refactoring import RenameRefactoring


def test_rename_variable(tmp_path):
    file_path = tmp_path / "sample.py"
    file_path.write_text(
        "old_name = 10\n"
        "result = old_name + 5\n",
        encoding="utf-8",
    )

    refactoring = RenameRefactoring()
    result = refactoring.rename_symbol(file_path, "old_name", "new_name")

    updated = file_path.read_text(encoding="utf-8")

    assert "new_name = 10" in updated
    assert "result = new_name + 5" in updated
    assert result["success"] is True
    assert result["occurrences_renamed"] == 2


def test_rename_function_and_call(tmp_path):
    file_path = tmp_path / "sample.py"
    file_path.write_text(
        "def old_function():\n"
        "    return 10\n"
        "\n"
        "result = old_function()\n",
        encoding="utf-8",
    )

    refactoring = RenameRefactoring()
    refactoring.rename_symbol(file_path, "old_function", "new_function")

    updated = file_path.read_text(encoding="utf-8")

    assert "def new_function():" in updated
    assert "result = new_function()" in updated


def test_rename_class_and_reference(tmp_path):
    file_path = tmp_path / "sample.py"
    file_path.write_text(
        "class OldClass:\n"
        "    pass\n"
        "\n"
        "instance = OldClass()\n",
        encoding="utf-8",
    )

    refactoring = RenameRefactoring()
    refactoring.rename_symbol(file_path, "OldClass", "NewClass")

    updated = file_path.read_text(encoding="utf-8")

    assert "class NewClass:" in updated
    assert "instance = NewClass()" in updated


def test_rename_function_parameter(tmp_path):
    file_path = tmp_path / "sample.py"
    file_path.write_text(
        "def calculate(old_value):\n"
        "    return old_value + 5\n",
        encoding="utf-8",
    )

    refactoring = RenameRefactoring()
    refactoring.rename_symbol(file_path, "old_value", "new_value")

    updated = file_path.read_text(encoding="utf-8")

    assert "def calculate(new_value):" in updated
    assert "return new_value + 5" in updated


def test_rename_object_attribute(tmp_path):
    file_path = tmp_path / "sample.py"
    file_path.write_text(
        "class Example:\n"
        "    def __init__(self):\n"
        "        self.old_value = 10\n"
        "\n"
        "    def get_value(self):\n"
        "        return self.old_value\n",
        encoding="utf-8",
    )

    refactoring = RenameRefactoring()
    refactoring.rename_symbol(file_path, "old_value", "new_value")

    updated = file_path.read_text(encoding="utf-8")

    assert "self.new_value = 10" in updated
    assert "return self.new_value" in updated


def test_rename_rejects_missing_file(tmp_path):
    refactoring = RenameRefactoring()

    with pytest.raises(FileNotFoundError):
        refactoring.rename_symbol(
            tmp_path / "missing.py",
            "old_name",
            "new_name",
        )


def test_rename_rejects_invalid_identifier(tmp_path):
    file_path = tmp_path / "sample.py"
    file_path.write_text("value = 10\n", encoding="utf-8")

    refactoring = RenameRefactoring()

    with pytest.raises(ValueError):
        refactoring.rename_symbol(file_path, "value", "invalid name")


def test_rename_rejects_same_name(tmp_path):
    file_path = tmp_path / "sample.py"
    file_path.write_text("value = 10\n", encoding="utf-8")

    refactoring = RenameRefactoring()

    with pytest.raises(ValueError):
        refactoring.rename_symbol(file_path, "value", "value")


def test_rename_rejects_missing_identifier(tmp_path):
    file_path = tmp_path / "sample.py"
    file_path.write_text("value = 10\n", encoding="utf-8")

    refactoring = RenameRefactoring()

    with pytest.raises(ValueError):
        refactoring.rename_symbol(file_path, "unknown", "new_name")


def test_rename_preserves_valid_python_syntax(tmp_path):
    file_path = tmp_path / "sample.py"
    file_path.write_text(
        "def old_function():\n"
        "    value = 10\n"
        "    return value\n",
        encoding="utf-8",
    )

    refactoring = RenameRefactoring()
    refactoring.rename_symbol(file_path, "old_function", "new_function")

    import ast

    ast.parse(file_path.read_text(encoding="utf-8"))
