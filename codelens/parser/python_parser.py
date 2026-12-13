
"""
Python Parser

Reads Python source files and converts them into
Abstract Syntax Trees (AST).
"""

import ast
from pathlib import Path


class PythonParser:
    """Parses individual Python source files."""

    @staticmethod
    def parse_file(file_path):
        """
        Read a Python file and convert its source code into an AST.

        Args:
            file_path: Path to the Python source file.

        Returns:
            ast.Module: The parsed Abstract Syntax Tree.

        Raises:
            FileNotFoundError: If the Python file does not exist.
            ValueError: If the provided file is not a Python file.
            SyntaxError: If the Python source contains invalid syntax.
        """

        path = Path(file_path)

        if not path.exists() or not path.is_file():
            raise FileNotFoundError(
                f"Python file not found: {path}"
            )

        if path.suffix != ".py":
            raise ValueError(
                f"Expected a Python file, received: {path.name}"
            )

        source_code = path.read_text(encoding="utf-8")

        syntax_tree = ast.parse(
            source_code,
            filename=str(path)
        )

        return syntax_tree
