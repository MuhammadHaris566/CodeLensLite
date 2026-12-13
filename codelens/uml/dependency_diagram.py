
from pathlib import Path
import re


class DependencyDiagramGenerator:
    """Generate a Mermaid diagram of internal project module dependencies."""

    @staticmethod
    def _module_name(file_path):
        """Convert a Python file path into a dotted module name."""
        path = Path(file_path).with_suffix("")
        parts = list(path.parts)

        if parts and parts[-1] == "__init__":
            parts.pop()

        return ".".join(parts)

    @staticmethod
    def _make_identifier(module_name):
        """Create a safe Mermaid node identifier."""
        identifier = re.sub(r"[^a-zA-Z0-9_]", "_", module_name)
        return f"module_{identifier}"

    def generate_diagram(self, project_data, output_path=None):
        """Generate a diagram containing only internal project dependencies."""

        modules = project_data.get("modules", [])

        # Map dotted module names to their original module paths.
        module_names = {
            self._module_name(module["path"]): module["path"]
            for module in modules
        }

        # Store dependency relationships.
        dependencies = set()

        for module in modules:
            source_name = self._module_name(module["path"])

            for imported in module.get("imports", []):
                imported_name = imported.get("module")

                if not imported_name:
                    continue

                # Find the most specific matching internal module.
                matching_modules = [
                    target_name
                    for target_name in module_names
                    if (
                        imported_name == target_name
                        or imported_name.startswith(target_name + ".")
                    )
                ]

                if matching_modules:
                    target_name = max(matching_modules, key=len)

                    if source_name != target_name:
                        dependencies.add((source_name, target_name))

        # Build Mermaid diagram.
        lines = ["flowchart TD"]

        for module_name in sorted(module_names):
            identifier = self._make_identifier(module_name)
            lines.append(f'    {identifier}["{module_name}"]')

        for source, target in sorted(dependencies):
            source_id = self._make_identifier(source)
            target_id = self._make_identifier(target)
            lines.append(f"    {source_id} --> {target_id}")

        diagram = "\n".join(lines) + "\n"

        # Save diagram when an output path is provided.
        if output_path:
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            output_file.write_text(diagram, encoding="utf-8")

        return diagram
