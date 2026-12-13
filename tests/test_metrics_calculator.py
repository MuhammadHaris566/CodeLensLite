from codelens.analyzer.metrics_calculator import MetricsCalculator


def test_calculate_loc(tmp_path):
    """Calculate non-empty, non-comment lines of code."""

    source_file = tmp_path / "example.py"

    source_file.write_text(
        "# This is a comment\n"
        "\n"
        "def greet():\n"
        "    print('Hello')  # Greeting\n",
        encoding="utf-8",
    )

    project_data = {
        "modules": [
            {
                "path": str(source_file),
                "name": "example",
                "classes": [],
                "functions": [],
                "imports": [],
            }
        ]
    }

    calculator = MetricsCalculator()

    loc = calculator.calculate_loc(project_data)

    assert loc == 2


def test_calculate_cyclomatic_complexity(tmp_path):
    """Calculate complexity for functions with decision paths."""

    source_file = tmp_path / "example.py"

    source_file.write_text(
        "def simple():\n"
        "    return True\n"
        "\n"
        "def check_age(age):\n"
        "    if age >= 18:\n"
        "        return 'Adult'\n"
        "    else:\n"
        "        return 'Minor'\n",
        encoding="utf-8",
    )

    project_data = {
        "modules": [
            {
                "path": str(source_file),
                "name": "example",
                "classes": [],
                "functions": [],
                "imports": [],
            }
        ]
    }

    calculator = MetricsCalculator()

    results = calculator.calculate_cyclomatic_complexity(project_data)

    assert results[f"{source_file}::simple (line 1)"] == 1
    assert results[f"{source_file}::check_age (line 4)"] == 2


def test_calculate_module_coupling():
    """Count internal module dependencies without duplicates."""

    project_data = {
        "modules": [
            {
                "name": "app.main",
                "classes": [],
                "imports": [
                    {"module": "app.services"},
                    {"module": "app.services", "name": "UserService"},
                    {"module": "os"},
                ],
            },
            {
                "name": "app.services",
                "classes": [],
                "imports": [
                    {"module": "app.models"},
                ],
            },
            {
                "name": "app.models",
                "classes": [],
                "imports": [],
            },
        ]
    }

    calculator = MetricsCalculator()

    results = calculator.calculate_module_coupling(project_data)

    assert results["app.main"] == 1
    assert results["app.services"] == 1
    assert results["app.models"] == 0

def test_calculate_all_metrics(tmp_path):
    """Calculate all project metrics together."""

    source_file = tmp_path / "example.py"

    source_file.write_text(
        "class Calculator:\n"
        "    def add(self, a, b):\n"
        "        if a > 0:\n"
        "            return a + b\n"
        "        return b\n"
        "\n"
        "def greet():\n"
        "    print('Hello')\n",
        encoding="utf-8",
    )

    project_data = {
        "modules": [
            {
                "name": "example",
                "path": str(source_file),
                "classes": [
                    {
                        "name": "Calculator",
                        "methods": [
                            {"name": "add"},
                        ],
                        "attributes": [],
                    }
                ],
                "functions": [
                    {"name": "greet"},
                ],
                "imports": [],
            }
        ]
    }

    calculator = MetricsCalculator()

    results = calculator.calculate(project_data)

    assert results["loc"] == 7
    assert results["classes"] == 1
    assert results["methods"] == 1
    assert results["coupling"] == 0
    assert results["module_coupling"]["example"] == 0

    complexity_values = list(
        results["cyclomatic_complexity"].values()
    )

    assert 2 in complexity_values
    assert 1 in complexity_values