from codelens.analyzer.smell_detector import SmellDetector
from codelens.config.smell_config import SmellConfig


def test_detect_long_method():
    """Detect a method exceeding the configured line threshold."""

    detector = SmellDetector(
        SmellConfig(long_method_lines=10)
    )

    project_data = {
        "modules": [
            {
                "path": "example.py",
                "classes": [
                    {
                        "name": "Example",
                        "methods": [
                            {
                                "name": "long_function",
                                "line": 5,
                                "end_line": 25,
                            }
                        ],
                        "attributes": [],
                    }
                ],
            }
        ]
    }

    smells = detector.detect_long_methods(project_data)

    assert len(smells) == 1
    assert smells[0]["name"] == "Long Method"
    assert smells[0]["severity"] == "High"
    assert smells[0]["line"] == 5
    assert "21 lines" in smells[0]["description"]


def test_detect_god_class_by_methods():
    """Detect a class containing too many methods."""

    detector = SmellDetector(
        SmellConfig(god_class_methods=2)
    )

    project_data = {
        "modules": [
            {
                "path": "example.py",
                "classes": [
                    {
                        "name": "LargeClass",
                        "line": 1,
                        "methods": [
                            {"name": "method_one", "line": 2},
                            {"name": "method_two", "line": 5},
                            {"name": "method_three", "line": 8},
                        ],
                        "attributes": [],
                    }
                ],
            }
        ]
    }

    smells = detector.detect_god_classes(project_data)

    assert len(smells) == 1
    assert smells[0]["name"] == "God Class"
    assert smells[0]["severity"] == "High"
    assert "3 methods" in smells[0]["description"]


def test_detect_god_class_by_attributes():
    """Detect a class containing too many attributes."""

    detector = SmellDetector(
        SmellConfig(god_class_attributes=2)
    )

    project_data = {
        "modules": [
            {
                "path": "example.py",
                "classes": [
                    {
                        "name": "LargeClass",
                        "line": 1,
                        "methods": [],
                        "attributes": ["name", "age", "address"],
                    }
                ],
            }
        ]
    }

    smells = detector.detect_god_classes(project_data)

    assert len(smells) == 1
    assert smells[0]["name"] == "God Class"
    assert "3 attributes" in smells[0]["description"]


def test_no_smells_within_thresholds():
    """Do not report classes or methods within configured thresholds."""

    detector = SmellDetector(
        SmellConfig(
            long_method_lines=30,
            god_class_methods=10,
            god_class_attributes=10,
        )
    )

    project_data = {
        "modules": [
            {
                "path": "example.py",
                "classes": [
                    {
                        "name": "SmallClass",
                        "line": 1,
                        "methods": [
                            {
                                "name": "short_method",
                                "line": 5,
                                "end_line": 10,
                            }
                        ],
                        "attributes": ["name"],
                    }
                ],
            }
        ]
    }

    smells = detector.analyze(project_data)

    assert smells == []


def test_detect_high_coupling():
    """Detect a module with too many internal dependencies."""

    from codelens.analyzer.smell_detector import SmellDetector

    detector = SmellDetector()

    project_data = {
        "modules": [
            {
                "name": "module_a",
                "path": "module_a.py",
                "imports": [
                    {"module": "module_b", "name": None},
                    {"module": "module_c", "name": None},
                    {"module": "module_d", "name": None},
                    {"module": "module_e", "name": None},
                    {"module": "module_f", "name": None},
                    {"module": "module_g", "name": None},
                    {"module": "os", "name": None},
                ],
            },
            {"name": "module_b", "path": "module_b.py", "imports": []},
            {"name": "module_c", "path": "module_c.py", "imports": []},
            {"name": "module_d", "path": "module_d.py", "imports": []},
            {"name": "module_e", "path": "module_e.py", "imports": []},
            {"name": "module_f", "path": "module_f.py", "imports": []},
            {"name": "module_g", "path": "module_g.py", "imports": []},
        ],
    }

    smells = detector.detect_high_coupling(project_data)

    assert len(smells) == 1
    assert smells[0]["name"] == "High Coupling"
    assert "6 internal modules" in smells[0]["description"]


def test_no_high_coupling_within_threshold():
    """Do not report modules within the coupling threshold."""

    from codelens.analyzer.smell_detector import SmellDetector

    detector = SmellDetector()

    project_data = {
        "modules": [
            {
                "name": "module_a",
                "path": "module_a.py",
                "imports": [
                    {"module": "module_b", "name": None},
                    {"module": "module_c", "name": None},
                    {"module": "os", "name": None},
                ],
            },
            {"name": "module_b", "path": "module_b.py", "imports": []},
            {"name": "module_c", "path": "module_c.py", "imports": []},
        ],
    }

    smells = detector.detect_high_coupling(project_data)

    assert smells == []


def test_detect_duplicate_code(tmp_path):
    """Detect identical code blocks in two different Python files."""

    from codelens.analyzer.smell_detector import SmellDetector

    detector = SmellDetector()

    duplicate_code = (
        "def calculate_total():\n"
        "    price = 100\n"
        "    tax = 10\n"
        "    discount = 5\n"
        "    total = price + tax - discount\n"
        "    return total\n"
    )

    file_one = tmp_path / "module_one.py"
    file_two = tmp_path / "module_two.py"

    file_one.write_text(duplicate_code, encoding="utf-8")
    file_two.write_text(duplicate_code, encoding="utf-8")

    project_data = {
        "modules": [
            {"name": "module_one", "path": str(file_one)},
            {"name": "module_two", "path": str(file_two)},
        ]
    }

    smells = detector.detect_duplicate_code(project_data)

    assert len(smells) == 1
    assert smells[0]["name"] == "Duplicate Code"
    assert smells[0]["severity"] == "Medium"


def test_no_duplicate_code_in_unique_files(tmp_path):
    """Do not report unique code blocks as duplicates."""

    from codelens.analyzer.smell_detector import SmellDetector

    detector = SmellDetector()

    file_one = tmp_path / "module_one.py"
    file_two = tmp_path / "module_two.py"

    file_one.write_text(
        "def calculate_price():\n"
        "    price = 100\n"
        "    return price\n",
        encoding="utf-8",
    )

    file_two.write_text(
        "def calculate_tax():\n"
        "    tax = 20\n"
        "    return tax\n",
        encoding="utf-8",
    )

    project_data = {
        "modules": [
            {"name": "module_one", "path": str(file_one)},
            {"name": "module_two", "path": str(file_two)},
        ]
    }

    smells = detector.detect_duplicate_code(project_data)

    assert smells == []
