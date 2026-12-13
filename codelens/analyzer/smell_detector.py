
class SmellDetector:
    """Detect code smells using extracted Python project information."""

    def __init__(self, config=None):
        from codelens.config.smell_config import SmellConfig

        self.config = config or SmellConfig()
        self.config.validate()

    def detect_long_methods(self, project_data):
        """Detect methods exceeding the configured line threshold."""

        smells = []

        for module in project_data.get("modules", []):
            for class_data in module.get("classes", []):
                for method in class_data.get("methods", []):
                    start_line = method.get("line")
                    end_line = method.get("end_line")

                    if start_line is None or end_line is None:
                        continue

                    method_length = end_line - start_line + 1

                    if method_length > self.config.long_method_lines:
                        smells.append({
                            "name": "Long Method",
                            "severity": "High",
                            "file": module.get("path"),
                            "line": start_line,
                            "description": (
                                f"Method '{method['name']}' contains "
                                f"{method_length} lines."
                            ),
                            "recommendation": (
                                "Break this method into smaller methods."
                            ),
                        })

        return smells

    def detect_god_classes(self, project_data):
        """Detect classes with excessive methods or attributes."""

        smells = []

        for module in project_data.get("modules", []):
            for class_data in module.get("classes", []):
                method_count = len(class_data.get("methods", []))
                attribute_count = len(class_data.get("attributes", []))

                if (
                    method_count > self.config.god_class_methods
                    or attribute_count > self.config.god_class_attributes
                ):
                    smells.append({
                        "name": "God Class",
                        "severity": "High",
                        "file": module.get("path"),
                        "line": class_data.get("line"),
                        "description": (
                            f"Class '{class_data['name']}' contains "
                            f"{method_count} methods and "
                            f"{attribute_count} attributes."
                        ),
                        "recommendation": (
                            "Split the class into smaller classes "
                            "with separate responsibilities."
                        ),
                    })

        return smells

    
    def detect_high_coupling(self, project_data):
        """Detect modules that depend on too many internal modules."""

        smells = []

        modules = project_data.get("modules", [])

        # Get the names of all modules belonging to this project.
        internal_modules = {
            module.get("name")
            for module in modules
            if module.get("name")
        }

        for module in modules:
            dependencies = set()

            for import_data in module.get("imports", []):
                imported_module = import_data.get("module")
                imported_name = import_data.get("name")

                if not imported_module:
                    continue

                # Handle both regular and from-import statements.
                candidates = {imported_module}

                if imported_name:
                    candidates.add(
                        f"{imported_module}.{imported_name}"
                    )

                # Count only dependencies belonging to this project.
                for candidate in candidates:
                    if candidate in internal_modules:
                        dependencies.add(candidate)

            dependency_count = len(dependencies)

            if (
                dependency_count
                > self.config.high_coupling_dependencies
            ):
                smells.append({
                    "name": "High Coupling",
                    "severity": "High",
                    "file": module.get("path"),
                    "line": None,
                    "description": (
                        f"Module '{module.get('name')}' depends on "
                        f"{dependency_count} internal modules."
                    ),
                    "recommendation": (
                        "Reduce dependencies by separating "
                        "responsibilities and introducing suitable "
                        "abstractions."
                    ),
                })

        return smells

    
    
    def detect_duplicate_code(self, project_data):
        """Detect repeated non-overlapping code blocks across modules."""

        from pathlib import Path

        smells = []
        block_size = self.config.duplicate_code_lines
        occurrences = {}

        for module in project_data.get("modules", []):
            file_path = module.get("path")

            if not file_path:
                continue

            try:
                source_lines = Path(file_path).read_text(
                    encoding="utf-8"
                ).splitlines()
            except (OSError, UnicodeDecodeError):
                continue

            code_lines = []

            for line_number, line in enumerate(source_lines, start=1):
                normalized = line.strip()

                if not normalized or normalized.startswith("#"):
                    continue

                code_lines.append((normalized, line_number))

            for index in range(len(code_lines) - block_size + 1):
                block = tuple(
                    line[0]
                    for line in code_lines[index:index + block_size]
                )

                start_line = code_lines[index][1]

                occurrences.setdefault(block, []).append({
                    "file": file_path,
                    "line": start_line,
                })

        
        # Report only once for each duplicated pair of files.
        reported_pairs = set()

        for block, locations in occurrences.items():
            if len(locations) < 2:
                continue

            first_location = locations[0]

            for duplicate_location in locations[1:]:
                pair_key = (
                    first_location["file"],
                    duplicate_location["file"],
                )

                if pair_key in reported_pairs:
                    continue

                reported_pairs.add(pair_key)

                smells.append({
                    "name": "Duplicate Code",
                    "severity": "Medium",
                    "file": duplicate_location["file"],
                    "line": duplicate_location["line"],
                    "description": (
                        f"A block of at least {block_size} consecutive "
                        f"code lines is duplicated. Original occurrence: "
                        f"{first_location['file']} "
                        f"(line {first_location['line']})."
                    ),
                    "recommendation": (
                        "Extract the repeated logic into a reusable "
                        "function or method."
                    ),
                })

        return smells


    def analyze(self, project_data):
        """Run all currently implemented smell detectors."""

        smells = []
        smells.extend(self.detect_long_methods(project_data))
        smells.extend(self.detect_god_classes(project_data))
        smells.extend(self.detect_high_coupling(project_data))
        smells.extend(self.detect_duplicate_code(project_data))

        return smells
