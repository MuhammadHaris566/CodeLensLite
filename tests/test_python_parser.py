
import ast
import pytest

from codelens.parser.python_parser import PythonParser
from codelens.parser.structure_extractor import StructureExtractor
from codelens.parser.project_parser import ProjectParser


def test_parse_valid_python_file(tmp_path):
    """Verify that a valid Python file is parsed."""

    python_file = tmp_path / "example.py"

    python_file.write_text(
        "print('Hello World')",
        encoding="utf-8"
    )

    result = PythonParser.parse_file(python_file)

    assert isinstance(result, ast.Module)


def test_parse_nonexistent_file():
    """Verify that missing files raise FileNotFoundError."""

    with pytest.raises(FileNotFoundError):
        PythonParser.parse_file("missing.py")


def test_parse_non_python_file(tmp_path):
    """Verify that non-Python files are rejected."""

    text_file = tmp_path / "example.txt"

    text_file.write_text(
        "This is not Python.",
        encoding="utf-8"
    )

    with pytest.raises(ValueError):
        PythonParser.parse_file(text_file)


def test_parse_invalid_python_syntax(tmp_path):
    """Verify that invalid Python syntax is detected."""

    python_file = tmp_path / "invalid.py"

    python_file.write_text(
        "def broken_function(:",
        encoding="utf-8"
    )

    with pytest.raises(SyntaxError):
        PythonParser.parse_file(python_file)


def test_extract_class_information():
    """Verify that classes and their information are extracted."""

    source_code = """
class Student:
    university = "NUML"

    def study(self):
        pass
"""

    syntax_tree = ast.parse(source_code)

    result = StructureExtractor.extract_structure(syntax_tree)

    assert len(result["classes"]) == 1
    assert result["classes"][0]["name"] == "Student"
    assert "university" in result["classes"][0]["attributes"]
    assert result["classes"][0]["methods"][0]["name"] == "study"


def test_extract_standalone_functions():
    """Verify that standalone functions are extracted."""

    source_code = """
def calculate_marks():
    pass

def display_result():
    pass
"""

    syntax_tree = ast.parse(source_code)

    result = StructureExtractor.extract_structure(syntax_tree)

    assert len(result["functions"]) == 2
    assert result["functions"][0]["name"] == "calculate_marks"
    assert result["functions"][1]["name"] == "display_result"


def test_extract_inheritance():
    """Verify that class inheritance is extracted."""

    source_code = """
class Animal:
    pass

class Dog(Animal):
    pass
"""

    syntax_tree = ast.parse(source_code)

    result = StructureExtractor.extract_structure(syntax_tree)

    dog_class = result["classes"][1]

    assert dog_class["name"] == "Dog"
    assert dog_class["inheritance"] == ["Animal"]


def test_extract_multiple_classes():
    """Verify that multiple classes are extracted."""

    source_code = """
class Student:
    pass

class Teacher:
    pass
"""

    syntax_tree = ast.parse(source_code)

    result = StructureExtractor.extract_structure(syntax_tree)

    assert len(result["classes"]) == 2


def test_extractor_rejects_invalid_input():
    """Verify that non-AST input is rejected."""

    with pytest.raises(TypeError):
        StructureExtractor.extract_structure("not an AST")


def test_extract_instance_attributes():
    """Verify that instance attributes are extracted."""

    source_code = """
class Student:
    def __init__(self, name, age):
        self.name = name
        self.age = age
"""

    syntax_tree = ast.parse(source_code)

    result = StructureExtractor.extract_structure(syntax_tree)

    student = result["classes"][0]

    assert "name" in student["attributes"]
    assert "age" in student["attributes"]


def test_extract_regular_imports():
    """Verify that regular imports are extracted."""

    source_code = """
import os
import pandas as pd
"""

    syntax_tree = ast.parse(source_code)

    result = StructureExtractor.extract_structure(syntax_tree)

    assert len(result["imports"]) == 2
    assert result["imports"][0]["module"] == "os"
    assert result["imports"][1]["module"] == "pandas"
    assert result["imports"][1]["alias"] == "pd"


def test_extract_from_imports():
    """Verify that from-import statements are extracted."""

    source_code = """
from pathlib import Path
from collections import Counter as MyCounter
"""

    syntax_tree = ast.parse(source_code)

    result = StructureExtractor.extract_structure(syntax_tree)

    assert len(result["imports"]) == 2

    assert result["imports"][0]["module"] == "pathlib"
    assert result["imports"][0]["name"] == "Path"

    assert result["imports"][1]["module"] == "collections"
    assert result["imports"][1]["name"] == "Counter"
    assert result["imports"][1]["alias"] == "MyCounter"


def test_extract_imports_inside_functions():
    """Verify that imports inside functions are extracted."""

    source_code = """
def load_data():
    import pandas
    from pathlib import Path
"""

    syntax_tree = ast.parse(source_code)

    result = StructureExtractor.extract_structure(syntax_tree)

    modules = [item["module"] for item in result["imports"]]

    assert "pandas" in modules
    assert "pathlib" in modules


def test_extract_imports_inside_classes():
    """Verify that imports inside class methods are extracted."""

    source_code = """
class Database:
    def connect(self):
        import sqlite3
        from os import path
"""

    syntax_tree = ast.parse(source_code)

    result = StructureExtractor.extract_structure(syntax_tree)

    modules = [item["module"] for item in result["imports"]]

    assert "sqlite3" in modules
    assert "os" in modules


def test_parse_project_multiple_python_files(tmp_path):
    """Verify that multiple Python files are parsed."""

    (tmp_path / "main.py").write_text(
        "def main():\n    pass\n",
        encoding="utf-8"
    )

    (tmp_path / "database.py").write_text(
        "class Database:\n    pass\n",
        encoding="utf-8"
    )

    parser = ProjectParser()
    result = parser.parse_project(tmp_path)

    assert result["total_modules"] == 2
    assert len(result["modules"]) == 2
    assert result["total_errors"] == 0


def test_parse_project_nested_directories(tmp_path):
    """Verify that Python files in nested directories are found."""

    models_dir = tmp_path / "models"
    models_dir.mkdir()

    (models_dir / "student.py").write_text(
        "class Student:\n    pass\n",
        encoding="utf-8"
    )

    parser = ProjectParser()
    result = parser.parse_project(tmp_path)

    assert result["total_modules"] == 1
    assert result["modules"][0]["path"] == "models\\student.py" or (
        result["modules"][0]["path"] == "models/student.py"
    )


def test_parse_project_skips_invalid_syntax(tmp_path):
    """Verify that files with syntax errors are recorded and skipped."""

    (tmp_path / "valid.py").write_text(
        "print('Valid Python')",
        encoding="utf-8"
    )

    (tmp_path / "invalid.py").write_text(
        "def broken_function(:",
        encoding="utf-8"
    )

    parser = ProjectParser()
    result = parser.parse_project(tmp_path)

    assert result["total_modules"] == 1
    assert result["total_errors"] == 1
    assert result["errors"][0]["file"] == "invalid.py"


def test_parse_project_excludes_virtual_environments(tmp_path):
    """Verify that virtual environment files are excluded."""

    venv_dir = tmp_path / ".venv"
    venv_dir.mkdir()

    (venv_dir / "ignored.py").write_text(
        "print('Ignored')",
        encoding="utf-8"
    )

    (tmp_path / "main.py").write_text(
        "print('Included')",
        encoding="utf-8"
    )

    parser = ProjectParser()
    result = parser.parse_project(tmp_path)

    assert result["total_modules"] == 1
    assert result["modules"][0]["name"] == "main"


def test_parse_project_nonexistent_directory():
    """Verify that nonexistent repository paths are rejected."""

    parser = ProjectParser()

    with pytest.raises(FileNotFoundError):
        parser.parse_project("missing_repository")


def test_parse_project_excludes_all_generated_directories(tmp_path):
    """Verify that generated and environment directories are excluded."""

    excluded_directories = [
        ".git",
        ".venv",
        "venv",
        "__pycache__",
        "output",
        ".pytest_cache",
        ".mypy_cache",
        ".tox",
        "build",
        "dist"
    ]

    for directory in excluded_directories:
        folder = tmp_path / directory
        folder.mkdir()

        (folder / "ignored.py").write_text(
            "print('This file should be ignored')",
            encoding="utf-8"
        )

    (tmp_path / "main.py").write_text(
        "print('This file should be included')",
        encoding="utf-8"
    )

    parser = ProjectParser()
    result = parser.parse_project(tmp_path)

    assert result["total_modules"] == 1
    assert result["modules"][0]["name"] == "main"
    assert result["total_errors"] == 0


def test_extract_class_association_from_object_creation():
    """Verify associations created through object instantiation."""

    source_code = """
class Engine:
    pass

class Car:
    def __init__(self):
        self.engine = Engine()
"""

    result = StructureExtractor.extract_structure(
        ast.parse(source_code)
    )

    assert {
        "source": "Car",
        "target": "Engine",
        "relationship": "uses"
    } in result["associations"]


def test_extract_class_association_from_type_annotation():
    """Verify associations detected through type annotations."""

    source_code = """
class Engine:
    pass

class Car:
    def __init__(self, engine: Engine):
        self.engine = engine
"""

    result = StructureExtractor.extract_structure(
        ast.parse(source_code)
    )

    assert {
        "source": "Car",
        "target": "Engine",
        "relationship": "uses"
    } in result["associations"]


def test_extract_multiple_class_associations():
    """Verify multiple associations are extracted."""

    source_code = """
class Engine:
    pass

class Wheel:
    pass

class Car:
    def __init__(self):
        self.engine = Engine()
        self.wheel = Wheel()
"""

    result = StructureExtractor.extract_structure(
        ast.parse(source_code)
    )

    car_associations = [
        item["target"]
        for item in result["associations"]
        if item["source"] == "Car"
    ]

    assert car_associations == ["Engine", "Wheel"]

def test_parse_project_detects_cross_module_associations(tmp_path):
    """Verify associations between classes in different modules."""

    (tmp_path / "engine.py").write_text(
        "class Engine:\n    pass\n",
        encoding="utf-8"
    )

    (tmp_path / "car.py").write_text(
        """
class Car:
    def __init__(self):
        self.engine = Engine()
""",
        encoding="utf-8"
    )

    parser = ProjectParser()
    result = parser.parse_project(tmp_path)

    associations = [
        association
        for module in result["modules"]
        for association in module["associations"]
    ]

    assert {
        "source": "Car",
        "target": "Engine",
        "relationship": "uses"
    } in associations

def test_parse_project_generates_fully_qualified_module_names(tmp_path):
    """Ensure nested Python files receive fully qualified module names."""

    package_dir = tmp_path / "sample_package" / "services"
    package_dir.mkdir(parents=True)

    python_file = package_dir / "user_service.py"
    python_file.write_text(
        "class UserService:\n"
        "    pass\n",
        encoding="utf-8"
    )

    parser = ProjectParser()
    project_data = parser.parse_project(tmp_path)

    module_names = [
        module["name"]
        for module in project_data["modules"]
    ]

    assert "sample_package.services.user_service" in module_names