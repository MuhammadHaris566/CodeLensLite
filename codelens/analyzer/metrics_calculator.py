"""
CodeLens Lite
Code Metrics Calculator

Calculates software quality metrics for Python repositories.
"""
import ast

class MetricsCalculator:
    """Calculate code quality metrics for a Python project."""

    def calculate_loc(self, project_data):
        """
        Calculate total non-empty, non-comment Python lines.

        Args:
            project_data (dict): Parsed Python project information.

        Returns:
            int: Total lines of code.
        """

        total_loc = 0

        for module in project_data["modules"]:
            file_path = module["path"]

            try:
                with open(file_path, "r", encoding="utf-8") as source_file:
                    for line in source_file:
                        stripped_line = line.strip()

                        if stripped_line and not stripped_line.startswith("#"):
                            total_loc += 1

            except (OSError, UnicodeError):
                continue

        return total_loc

    def calculate_cyclomatic_complexity(self, project_data):
        """
        Calculate cyclomatic complexity for every function and method.

        Returns:
            dict: Complexity values indexed by file, function name and line.
        """

        complexity_results = {}

        decision_nodes = (
            ast.If,
            ast.For,
            ast.AsyncFor,
            ast.While,
            ast.IfExp,
            ast.ExceptHandler,
        )

        for module in project_data["modules"]:
            file_path = module["path"]

            try:
                with open(file_path, "r", encoding="utf-8") as source_file:
                    source_code = source_file.read()

                syntax_tree = ast.parse(source_code, filename=file_path)

            except (OSError, UnicodeError, SyntaxError):
                continue

            function_nodes = [
                node
                for node in ast.walk(syntax_tree)
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            ]

            for function_node in function_nodes:
                complexity = 1
                nodes_to_visit = [function_node]

                while nodes_to_visit:
                    current_node = nodes_to_visit.pop()

                    for child in ast.iter_child_nodes(current_node):

                        # Do not include nested functions or classes.
                        if isinstance(
                            child,
                            (
                                ast.FunctionDef,
                                ast.AsyncFunctionDef,
                                ast.ClassDef,
                            ),
                        ):
                            continue

                        nodes_to_visit.append(child)

                    if isinstance(current_node, decision_nodes):
                        complexity += 1

                    elif isinstance(current_node, ast.BoolOp):
                        complexity += len(current_node.values) - 1

                result_key = (
                    f"{file_path}::{function_node.name}"
                    f" (line {function_node.lineno})"
                )

                complexity_results[result_key] = complexity

        return complexity_results

    def calculate_module_coupling(self, project_data):
        """
        Calculate internal module dependencies.

        Returns:
            dict: Internal dependency count for each module.
        """

        module_names = {
            module["name"]
            for module in project_data["modules"]
        }

        coupling_results = {}

        for module in project_data["modules"]:
            dependencies = set()

            for imported in module["imports"]:
                imported_module = imported.get("module")

                imported_name = imported.get("name")

                candidates = set()

                if imported_module:
                    candidates.add(imported_module)

                if imported_module and imported_name:
                    candidates.add(
                        f"{imported_module}.{imported_name}"
                    )

                elif imported_name:
                    candidates.add(imported_name)

                for candidate in candidates:
                    matching_modules = [
                        name
                        for name in module_names
                        if candidate == name or candidate.startswith(name + ".")
                    ]

                    if matching_modules:
                        dependencies.add(max(matching_modules, key=len))

            coupling_results[module["name"]] = len(dependencies)

        return coupling_results

    def calculate(self, project_data):
        """
        Calculate all code quality metrics for a Python project.

        Args:
            project_data (dict): Parsed Python project information.

        Returns:
            dict: Complete project metrics.
        """

        total_classes = 0
        total_methods = 0

        for module in project_data["modules"]:
            total_classes += len(module["classes"])

            for class_data in module["classes"]:
                total_methods += len(class_data["methods"])

        # Calculate individual metrics.
        total_loc = self.calculate_loc(project_data)

        complexity_results = self.calculate_cyclomatic_complexity(
            project_data
        )

        module_coupling = self.calculate_module_coupling(
            project_data
        )

        total_coupling = sum(module_coupling.values())

        return {
            "loc": total_loc,
            "classes": total_classes,
            "methods": total_methods,
            "cyclomatic_complexity": complexity_results,
            "coupling": total_coupling,
            "module_coupling": module_coupling,
        }