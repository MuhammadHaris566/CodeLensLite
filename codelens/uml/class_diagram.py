
"""
Class Diagram Generator

Generates Mermaid UML class diagrams from parsed project data.
"""

from pathlib import Path
import re


class ClassDiagramGenerator:
    """Generates Mermaid class diagrams."""

    @staticmethod
    def _make_identifier(name, index):
        """Create a safe, unique Mermaid class identifier."""

        safe_name = re.sub(r"\W", "_", name)

        if not safe_name or safe_name[0].isdigit():
            safe_name = f"Class_{safe_name}"

        return f"{safe_name}_{index}"

    def generate_diagram(self, project_data, output_path=None):
        """Generate and optionally save a Mermaid class diagram."""

        modules = project_data.get("modules", [])

        classes = []

        for module in modules:
            for class_data in module.get("classes", []):
                classes.append({
                    **class_data,
                    "module": module.get("path", module.get("name", "unknown"))
                })

        if not classes:
            diagram = "classDiagram\n"
        else:
            diagram = "classDiagram\n"

            # Create unique identifiers for every class.
            identifiers = {}

            for index, class_data in enumerate(classes):
                key = (class_data["module"], class_data["name"])

                identifiers[key] = self._make_identifier(
                    class_data["name"],
                    index
                )

            # Map class names to their identifiers.
            name_matches = {}

            for class_data in classes:
                name_matches.setdefault(
                    class_data["name"], []
                ).append(
                    identifiers[
                        (class_data["module"], class_data["name"])
                    ]
                )

            # Generate class definitions.
            for class_data in classes:

                key = (class_data["module"], class_data["name"])
                class_id = identifiers[key]

                diagram += f"\n    class {class_id} {{\n"

                for attribute in class_data.get("attributes", []):
                    diagram += f"        +{attribute}\n"

                for method in class_data.get("methods", []):
                    method_name = method["name"]
                    diagram += f"        +{method_name}()\n"

                diagram += "    }\n"

            # Generate inheritance relationships.
            for class_data in classes:

                key = (class_data["module"], class_data["name"])
                child_id = identifiers[key]

                for parent_name in class_data.get("inheritance", []):

                    parent_name = parent_name.split(".")[-1]
                    matches = name_matches.get(parent_name, [])

                    if len(matches) == 1:
                        diagram += (
                            f"\n    {matches[0]} <|-- {child_id}\n"
                        )

            # Generate associations.
            relationships = set()

            for module in modules:

                for association in module.get("associations", []):

                    source_name = association["source"]
                    target_name = association["target"]

                    source_matches = name_matches.get(source_name, [])
                    target_matches = name_matches.get(target_name, [])

                    if len(source_matches) != 1:
                        continue

                    if len(target_matches) != 1:
                        continue

                    source_id = source_matches[0]
                    target_id = target_matches[0]

                    if source_id == target_id:
                        continue

                    relationship = (
                        source_id,
                        target_id,
                        association.get("relationship", "uses")
                    )

                    relationships.add(relationship)

            for source_id, target_id, relationship in sorted(relationships):
                diagram += (
                    f"\n    {source_id} --> {target_id} : {relationship}\n"
                )

        # Save the generated diagram when an output path is provided.
        if output_path is not None:

            output_file = Path(output_path)
            output_file.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            output_file.write_text(
                diagram,
                encoding="utf-8"
            )

        return diagram
