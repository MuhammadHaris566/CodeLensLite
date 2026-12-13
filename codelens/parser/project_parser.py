
"""
Project Parser

Scans a repository, parses all Python files,
and combines their extracted structures.
"""

import ast
from pathlib import Path

from codelens.parser.python_parser import PythonParser
from codelens.parser.structure_extractor import StructureExtractor


class ProjectParser:
    """Parses all Python files within a project."""

    EXCLUDED_DIRECTORIES = {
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
    }

    def __init__(self):
        self.python_parser = PythonParser()
        self.structure_extractor = StructureExtractor()

    def parse_project(self, repository_path):
        """Parse every eligible Python file in a repository."""

        root = Path(repository_path)

        if not root.exists() or not root.is_dir():
            raise FileNotFoundError(
                f"Repository directory not found: {root}"
            )

        root = root.resolve()

        project_data = {
            "repository_path": str(root),
            "modules": [],
            "errors": []
        }

        parsed_trees = []

        python_files = sorted(
            file_path
            for file_path in root.rglob("*.py")
            if file_path.is_file()
            and not any(
                part in self.EXCLUDED_DIRECTORIES
                for part in file_path.relative_to(root).parts[:-1]
            )
        )

        for file_path in python_files:

            try:
                syntax_tree = self.python_parser.parse_file(
                    file_path
                )

                structure = self.structure_extractor.extract_structure(
                    syntax_tree
                )

                relative_path = file_path.relative_to(root).with_suffix("")

                module_name = ".".join(relative_path.parts)

                # Treat a package's __init__.py as the package itself.
                if module_name.endswith(".__init__"):
                    module_name = module_name[:-len(".__init__")]

                module_data = {
                    "name": module_name,
                    "path": str(file_path.relative_to(root)),
                    "classes": structure["classes"],
                    "functions": structure["functions"],
                    "imports": structure["imports"],
                    "associations": structure["associations"]
                }

                project_data["modules"].append(module_data)

                parsed_trees.append((module_data, syntax_tree))

            except (SyntaxError, UnicodeDecodeError) as error:

                project_data["errors"].append({
                    "file": str(file_path.relative_to(root)),
                    "error": str(error)
                })

                # Resolve class associations across the entire project.
        all_class_names = {
            class_data["name"]
            for module in project_data["modules"]
            for class_data in module["classes"]
        }

        for module_data, syntax_tree in parsed_trees:

            module_data["associations"] = []

            for node in syntax_tree.body:

                if isinstance(node, ast.ClassDef):

                    associations = (
                        self.structure_extractor._extract_associations(
                            node,
                            all_class_names
                        )
                    )

                    module_data["associations"].extend(
                        associations
                    )

        project_data["total_modules"] = len(
            project_data["modules"]
        )

        project_data["total_errors"] = len(
            project_data["errors"]
        )

        return project_data
