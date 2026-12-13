
import ast
import builtins
import textwrap
from pathlib import Path

from codelens.refactor.refactoring_strategy import RefactoringStrategy


class ExtractMethodRefactoring(RefactoringStrategy):
    """Extract a block of statements into a new function or class method."""

    def execute(self, file_path, function_name, start_line, end_line, new_method_name,):
        return self.extract_method( file_path, function_name, start_line, end_line, new_method_name,)

    def __init__(self, undo_manager=None):
        self.undo_manager = undo_manager

    def extract_method(
        self, file_path, function_name, start_line, end_line, new_method_name
    ):
        file_path = Path(file_path)

        if not file_path.is_file():
            raise FileNotFoundError(f"File not found: {file_path}")

        if not new_method_name.isidentifier() or new_method_name in dir(builtins):
            raise ValueError("New method name must be a valid identifier.")

        if start_line < 1 or end_line < start_line:
            raise ValueError("Invalid line range.")

        source = file_path.read_text(encoding="utf-8")
        lines = source.splitlines(keepends=True)
        tree = ast.parse(source, filename=str(file_path))

        # Locate the requested function or method.
        target = None
        containing_class = None

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                for child in node.body:
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        if child.name == function_name:
                            target = child
                            containing_class = node
                            break

            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name == function_name and target is None:
                    target = node

        if target is None:
            raise ValueError(f"Function or method '{function_name}' not found.")

        # Select complete, direct statements from the target function.
        selected = [
            statement
            for statement in target.body
            if statement.lineno >= start_line
            and statement.end_lineno <= end_line
        ]

        if not selected:
            raise ValueError("No complete statements found in the selected range.")

        if selected[0].lineno != start_line or selected[-1].end_lineno != end_line:
            raise ValueError(
                "Select a range that starts and ends on complete statement lines."
            )

        if any(
            isinstance(node, (ast.Return, ast.Yield, ast.YieldFrom, ast.Break, ast.Continue))
            for statement in selected
            for node in ast.walk(statement)
        ):
            raise ValueError(
                "The selected block contains return, yield, break, or continue. "
                "Extracting this block could change program behavior."
            )

        # Collect names read and assigned inside the selected block.
        loaded_names = set()
        assigned_names = set()

        for statement in selected:
            for node in ast.walk(statement):
                if isinstance(node, ast.Name):
                    if isinstance(node.ctx, ast.Load):
                        loaded_names.add(node.id)
                    elif isinstance(node.ctx, (ast.Store, ast.Del)):
                        assigned_names.add(node.id)

        # Find variables assigned in the block and used afterwards.
        later_nodes = [
            statement
            for statement in target.body
            if statement.lineno > end_line
        ]

        later_loaded_names = {
            node.id
            for statement in later_nodes
            for node in ast.walk(statement)
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
        }

        output_names = assigned_names & later_loaded_names

        output_names = sorted(output_names)

        # Identify variables that must be passed to the extracted helper.
        arguments = loaded_names - assigned_names
        arguments = {
            name for name in arguments
            if name not in dir(builtins)
        }

        is_method = containing_class is not None
        has_self = is_method and any(
            argument.arg == "self" for argument in target.args.args
        )

        if has_self:
            arguments.discard("self")

        parameters = sorted(arguments)

        if has_self:
            helper_parameters = ["self"] + parameters
            call = f"self.{new_method_name}({', '.join(parameters)})"
        else:
            helper_parameters = parameters
            call = f"{new_method_name}({', '.join(parameters)})"

        if output_names:
            call = f"{', '.join(output_names)} = {call}"

        # Preserve the original indentation.
        original_indent = lines[start_line - 1][
            :len(lines[start_line - 1]) -
            len(lines[start_line - 1].lstrip())
        ]

        selected_source = "".join(lines[start_line - 1:end_line])
        helper_body = textwrap.dedent(selected_source).rstrip()

        if output_names:
            helper_body += "\nreturn " + ", ".join(output_names)

        helper_indent = (
            " " * 4 if is_method else ""
        )

        helper_code = (
            f"\n{helper_indent}def {new_method_name}"
            f"({', '.join(helper_parameters)}):\n"
        )

        helper_code += textwrap.indent(
            helper_body,
            helper_indent + "    "
        ) + "\n"

        # Replace the selected statements with a helper call.
        replacement = f"{original_indent}{call}\n"

        updated_lines = (
            lines[:start_line - 1]
            + [replacement]
            + lines[end_line:]
        )

        # Add the helper after the containing function or class.
        insertion_line = (
            containing_class.end_lineno if is_method else target.end_lineno
        )

        updated_lines.insert(insertion_line, helper_code)

        updated_source = "".join(updated_lines)

        # Validate the result before saving.
        ast.parse(updated_source, filename=str(file_path))
        if self.undo_manager:
            self.undo_manager.record(
                file_path,
                source,
                "Extract Method",
            )
        file_path.write_text(updated_source, encoding="utf-8")

        return {
            "file": str(file_path),
            "original_function": function_name,
            "new_method": new_method_name,
            "start_line": start_line,
            "end_line": end_line,
            "parameters": helper_parameters,
            "success": True,
        }
