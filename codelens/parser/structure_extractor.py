
"""
Structure Extractor

Extracts classes, methods, attributes, functions,
inheritance, associations, and imports from Python AST.
"""

import ast


class StructureExtractor:
    """Extracts structural information from an AST."""

    @staticmethod
    def extract_structure(syntax_tree):
        """Extract structural information from a Python AST."""

        if not isinstance(syntax_tree, ast.Module):
            raise TypeError(
                "Expected an ast.Module object."
            )

        structure = {
            "classes": [],
            "functions": [],
            "imports": [],
            "associations": []
        }

        # First identify all classes in this module.
        class_names = {
            node.name
            for node in syntax_tree.body
            if isinstance(node, ast.ClassDef)
        }

        for node in syntax_tree.body:

            if isinstance(node, ast.ClassDef):

                class_data = {
                    "name": node.name,
                    "attributes": [],
                    "methods": [],
                    "inheritance": [
                        ast.unparse(base)
                        for base in node.bases
                    ],
                    "line": node.lineno
                }

                for class_node in node.body:

                    if isinstance(
                        class_node,
                        (ast.Assign, ast.AnnAssign)
                    ):
                        targets = (
                            class_node.targets
                            if isinstance(class_node, ast.Assign)
                            else [class_node.target]
                        )

                        for target in targets:
                            if isinstance(target, ast.Name):
                                class_data["attributes"].append(
                                    target.id
                                )

                    elif isinstance(
                        class_node,
                        (ast.FunctionDef, ast.AsyncFunctionDef)
                    ):

                        method_attributes = []

                        for child in ast.walk(class_node):

                            if isinstance(
                                child,
                                (
                                    ast.Assign,
                                    ast.AnnAssign,
                                    ast.AugAssign
                                )
                            ):
                                targets = (
                                    child.targets
                                    if isinstance(child, ast.Assign)
                                    else [child.target]
                                )

                                for target in targets:

                                    if (
                                        isinstance(target, ast.Attribute)
                                        and isinstance(
                                            target.value,
                                            ast.Name
                                        )
                                        and target.value.id in ("self", "cls")
                                    ):
                                        method_attributes.append(
                                            target.attr
                                        )

                        class_data["attributes"].extend(
                            attribute
                            for attribute in method_attributes
                            if attribute not in class_data["attributes"]
                        )

                        class_data["methods"].append({
                            "name": class_node.name,
                            "line": class_node.lineno
                        })

                structure["classes"].append(class_data)

                # Detect associations within this class.
                associations = StructureExtractor._extract_associations(
                    node,
                    class_names
                )

                structure["associations"].extend(associations)

            elif isinstance(
                node,
                (ast.FunctionDef, ast.AsyncFunctionDef)
            ):

                structure["functions"].append({
                    "name": node.name,
                    "line": node.lineno
                })

        # Extract imports from the entire AST.
        for node in ast.walk(syntax_tree):

            if isinstance(node, ast.Import):

                for alias in node.names:
                    structure["imports"].append({
                        "module": alias.name,
                        "name": None,
                        "alias": alias.asname,
                        "line": node.lineno
                    })

            elif isinstance(node, ast.ImportFrom):

                for alias in node.names:
                    structure["imports"].append({
                        "module": node.module,
                        "name": alias.name,
                        "alias": alias.asname,
                        "level": node.level,
                        "line": node.lineno
                    })

        return structure

    @staticmethod
    def _extract_associations(class_node, class_names):
        """Identify references to other known classes."""

        associations = set()

        for child in ast.walk(class_node):

            # Detect object creation, e.g. Engine().
            if isinstance(child, ast.Call):

                if (
                    isinstance(child.func, ast.Name)
                    and child.func.id in class_names
                    and child.func.id != class_node.name
                ):
                    associations.add(child.func.id)

            # Detect annotations, e.g. engine: Engine.
            elif isinstance(child, ast.Name):

                if (
                    isinstance(child.ctx, ast.Load)
                    and child.id in class_names
                    and child.id != class_node.name
                ):
                    associations.add(child.id)

        return [
            {
                "source": class_node.name,
                "target": target,
                "relationship": "uses"
            }
            for target in sorted(associations)
        ]
