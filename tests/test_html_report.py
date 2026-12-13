
import pytest

from codelens.report.html_report import HTMLReportGenerator


def test_generate_html_report(tmp_path):
    """Verify that an HTML report is generated successfully."""

    report_data = {
        "repository": {
            "name": "TestRepository",
            "url": "https://github.com/octocat/Hello-World",
            "branch": "main"
        },
        "metrics": {
            "loc": 150,
            "classes": 5,
            "methods": 12
        },
        "smells": [
            {
                "name": "Long Method",
                "severity": "High",
                "file": "example.py",
                "line": 25,
                "description": "Method contains too many lines.",
                "recommendation": "Break the method into smaller methods."
            }
        ],
        "diagrams": [
            {
                "name": "Class Diagram",
                "path": "output/diagrams/class_diagram.png"
            }
        ]
    }

    output_path = tmp_path / "reports" / "report.html"

    result = HTMLReportGenerator.generate_report(
        report_data,
        output_path
    )

    assert result == output_path
    assert output_path.exists()
    assert output_path.is_file()


def test_report_contains_repository_information(tmp_path):
    """Verify that repository information appears in the HTML."""

    report_data = {
        "repository": {
            "name": "MyRepository",
            "url": "https://github.com/user/repository",
            "branch": "main"
        },
        "metrics": {},
        "smells": [],
        "diagrams": []
    }

    output_path = tmp_path / "report.html"

    HTMLReportGenerator.generate_report(
        report_data,
        output_path
    )

    content = output_path.read_text(encoding="utf-8")

    assert "MyRepository" in content
    assert "https://github.com/user/repository" in content
    assert "main" in content


def test_report_contains_metrics(tmp_path):
    """Verify that code metrics appear in the HTML."""

    report_data = {
        "repository": {},
        "metrics": {
            "loc": 200,
            "classes": 8
        },
        "smells": [],
        "diagrams": []
    }

    output_path = tmp_path / "report.html"

    HTMLReportGenerator.generate_report(
        report_data,
        output_path
    )

    content = output_path.read_text(encoding="utf-8")

    assert "200" in content
    assert "Loc" in content
    assert "8" in content
    assert "Classes" in content


def test_report_contains_code_smells(tmp_path):
    """Verify that detected code smells appear in the HTML."""

    report_data = {
        "repository": {},
        "metrics": {},
        "smells": [
            {
                "name": "Long Method",
                "severity": "High",
                "file": "main.py",
                "line": 40,
                "description": "Method is too long.",
                "recommendation": "Extract smaller methods."
            }
        ],
        "diagrams": []
    }

    output_path = tmp_path / "report.html"

    HTMLReportGenerator.generate_report(
        report_data,
        output_path
    )

    content = output_path.read_text(encoding="utf-8")

    assert "Long Method" in content
    assert "High" in content
    assert "main.py" in content
    assert "40" in content
    assert "Extract smaller methods." in content


def test_report_contains_diagrams(tmp_path):
    """Verify that generated diagram references appear in the HTML."""

    report_data = {
        "repository": {},
        "metrics": {},
        "smells": [],
        "diagrams": [
            {
                "name": "Class Diagram",
                "path": "output/diagrams/class.png"
            }
        ]
    }

    output_path = tmp_path / "report.html"

    HTMLReportGenerator.generate_report(
        report_data,
        output_path
    )

    content = output_path.read_text(encoding="utf-8")

    assert "Class Diagram" in content
    assert "output/diagrams/class.png" in content


def test_report_handles_empty_data(tmp_path):
    """Verify that the report handles empty analysis results."""

    report_data = {
        "repository": {},
        "metrics": {},
        "smells": [],
        "diagrams": []
    }

    output_path = tmp_path / "report.html"

    HTMLReportGenerator.generate_report(
        report_data,
        output_path
    )

    content = output_path.read_text(encoding="utf-8")

    assert "No code smells reported." in content
    assert "No generated diagrams available." in content


def test_report_escapes_html_content(tmp_path):
    """Verify that user-provided HTML is escaped."""

    report_data = {
        "repository": {
            "name": "<script>alert('test')</script>"
        },
        "metrics": {},
        "smells": [],
        "diagrams": []
    }

    output_path = tmp_path / "report.html"

    HTMLReportGenerator.generate_report(
        report_data,
        output_path
    )

    content = output_path.read_text(encoding="utf-8")

    assert "<script>alert('test')</script>" not in content
    assert "&lt;script&gt;" in content


def test_report_rejects_invalid_report_data():
    """Verify that non-dictionary report data is rejected."""

    with pytest.raises(TypeError, match="dictionary"):
        HTMLReportGenerator.generate_report([])


def test_report_rejects_invalid_smell_data(tmp_path):
    """Verify that invalid smell entries are rejected."""

    report_data = {
        "repository": {},
        "metrics": {},
        "smells": ["Invalid smell"],
        "diagrams": []
    }

    with pytest.raises(TypeError, match="Each smell"):
        HTMLReportGenerator.generate_report(
            report_data,
            tmp_path / "report.html"
        )

def test_report_contains_cyclomatic_complexity(tmp_path):
    """Verify that function complexity appears in the HTML report."""

    report_data = {
        "repository": {},
        "metrics": {
            "loc": 200,
            "classes": 5,
            "methods": 10,
            "coupling": 3,
            "cyclomatic_complexity": {
                "main.py::calculate_total (line 10)": 4,
                "main.py::validate_input (line 25)": 2
            }
        },
        "smells": [],
        "diagrams": []
    }

    output_path = tmp_path / "report.html"

    HTMLReportGenerator.generate_report(
        report_data,
        output_path
    )

    content = output_path.read_text(encoding="utf-8")

    assert "Cyclomatic Complexity Analysis" in content
    assert "calculate_total" in content
    assert "validate_input" in content
    assert "Complexity Score" in content
    assert "4" in content
    assert "2" in content


def test_report_handles_missing_complexity_data(tmp_path):
    """Verify that missing complexity data is handled correctly."""

    report_data = {
        "repository": {},
        "metrics": {
            "loc": 100,
            "classes": 2
        },
        "smells": [],
        "diagrams": []
    }

    output_path = tmp_path / "report.html"

    HTMLReportGenerator.generate_report(
        report_data,
        output_path
    )

    content = output_path.read_text(encoding="utf-8")

    assert "Cyclomatic Complexity Analysis" in content
    assert "No complexity data available." in content