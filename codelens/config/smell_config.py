
class SmellConfig:
    """Configuration for code smell detection thresholds."""

    def __init__(
        self,
        long_method_lines=30,
        god_class_methods=10,
        god_class_attributes=10,
        high_coupling_dependencies=5,
        duplicate_code_lines=5,
    ):
        self.long_method_lines = long_method_lines
        self.god_class_methods = god_class_methods
        self.god_class_attributes = god_class_attributes
        self.high_coupling_dependencies = high_coupling_dependencies
        self.duplicate_code_lines = duplicate_code_lines

    def validate(self):
        """Ensure all configured thresholds are positive integers."""

        thresholds = {
            "long_method_lines": self.long_method_lines,
            "god_class_methods": self.god_class_methods,
            "god_class_attributes": self.god_class_attributes,
            "high_coupling_dependencies": self.high_coupling_dependencies,
            "duplicate_code_lines": self.duplicate_code_lines,
        }

        for name, value in thresholds.items():
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(
                    f"{name} must be a positive integer."
                )

        return True
