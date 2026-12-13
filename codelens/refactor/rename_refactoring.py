
import ast
import keyword
from pathlib import Path
import re

from codelens.refactor.refactoring_strategy import RefactoringStrategy


class RenameRefactoring(RefactoringStrategy):
    """Rename a Python identifier within a single source file."""

    def execute(self, file_path, old_name, new_name):
        return self.rename_symbol(file_path, old_name, new_name)

    def __init__(self, undo_manager=None):
        self.undo_manager = undo_manager

    def rename_symbol(self, file_path, old_name, new_name):
        file_path = Path(file_path)

        if not file_path.is_file():
            raise FileNotFoundError(f"File not found: {file_path}")

        if not old_name.isidentifier() or keyword.iskeyword(old_name):
            raise ValueError("Old name must be a valid Python identifier.")

        if not new_name.isidentifier() or keyword.iskeyword(new_name):
            raise ValueError("New name must be a valid Python identifier.")

        if old_name == new_name:
            raise ValueError("Old and new names must be different.")

        source = file_path.read_bytes()
        tree = ast.parse(source, filename=str(file_path))

        old_bytes = old_name.encode("utf-8")
        new_bytes = new_name.encode("utf-8")

        lines = source.splitlines(keepends=True)
        line_starts = []
        current_position = 0

        for line in lines:
            line_starts.append(current_position)
            current_position += len(line)

        replacements = set()

        for node in ast.walk(tree):

            # Variable references and assignments
            if isinstance(node, ast.Name) and node.id == old_name:
                start = line_starts[node.lineno - 1] + node.col_offset
                replacements.add((start, start + len(old_bytes)))

            # Function parameters
            elif isinstance(node, ast.arg) and node.arg == old_name:
                start = line_starts[node.lineno - 1] + node.col_offset
                replacements.add((start, start + len(old_bytes)))

            # Class and function declarations
            elif isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
            ) and node.name == old_name:
                line_start = line_starts[node.lineno - 1]
                line_end = line_start + len(lines[node.lineno - 1])
                header = source[line_start:line_end]

                if isinstance(node, ast.ClassDef):
                    pattern = rb"\bclass\s+" + re.escape(old_bytes) + rb"\b"
                else:
                    pattern = (
                        rb"\b(?:async\s+)?def\s+"
                        + re.escape(old_bytes)
                        + rb"\b"
                    )

                match = re.search(pattern, header)

                if match:
                    start = line_start + match.start() + match.group().rfind(old_bytes)
                    replacements.add((start, start + len(old_bytes)))

            # Object attributes, such as self.old_name
            elif isinstance(node, ast.Attribute) and node.attr == old_name:
                end = (
                    line_starts[node.end_lineno - 1]
                    + node.end_col_offset
                )
                start = end - len(old_bytes)
                replacements.add((start, end))

        if not replacements:
            raise ValueError(
                f"Identifier '{old_name}' was not found in the file."
            )

        updated_source = source

        for start, end in sorted(replacements, reverse=True):
            updated_source = (
                updated_source[:start]
                + new_bytes
                + updated_source[end:]
            )

        # Verify that the modified file still has valid Python syntax.
        ast.parse(updated_source, filename=str(file_path))

        if self.undo_manager:
            self.undo_manager.record(
                file_path,
                source,
                "Rename",
            )

        file_path.write_bytes(updated_source)

        return {
            "file": str(file_path),
            "old_name": old_name,
            "new_name": new_name,
            "occurrences_renamed": len(replacements),
            "success": True,
        }
