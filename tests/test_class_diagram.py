
import pytest

from codelens.uml.class_diagram import ClassDiagramGenerator


@pytest.fixture
def sample_project():
    """Provide sample project data for diagram generation."""

    return {
        "modules": [
            {
                "name": "vehicles",
                "path": "vehicles.py",
                "classes": [
                    {
                        "name": "Vehicle",
                        "attributes": ["brand", "speed"],
                        "methods": [
                            {"name": "start", "line": 5},
                            {"name": "stop", "line": 8}
                        ],
                        "inheritance": [],
                        "line": 1
                    },
                    {
                        "name": "Car",
                        "attributes": ["doors"],
                        "methods": [
                            {"name": "drive", "line": 12}
                        ],
                        "inheritance": ["Vehicle"],
                        "line": 10
                    },
                    {
                        "name": "Engine",
                        "attributes": ["horsepower"],
                        "methods": [
                            {"name": "ignite", "line": 18}
                        ],
                        "inheritance": [],
                        "line": 16
                    }
                ],
                "associations": [
                    {
                        "source": "Car",
                        "target": "Engine",
                        "relationship": "uses"
                    }
                ]
            }
        ]
    }


def test_generate_class_diagram(sample_project):
    """Verify that a Mermaid class diagram is generated."""

    generator = ClassDiagramGenerator()

    result = generator.generate_diagram(sample_project)

    assert result.startswith("classDiagram")
    assert "class Vehicle_0" in result
    assert "class Car_1" in result
    assert "class Engine_2" in result


def test_diagram_contains_attributes(sample_project):
    """Verify that class attributes appear in the diagram."""

    generator = ClassDiagramGenerator()

    result = generator.generate_diagram(sample_project)

    assert "+brand" in result
    assert "+speed" in result
    assert "+doors" in result


def test_diagram_contains_methods(sample_project):
    """Verify that class methods appear in the diagram."""

    generator = ClassDiagramGenerator()

    result = generator.generate_diagram(sample_project)

    assert "+start()" in result
    assert "+stop()" in result
    assert "+drive()" in result


def test_diagram_contains_inheritance(sample_project):
    """Verify that inheritance is represented."""

    generator = ClassDiagramGenerator()

    result = generator.generate_diagram(sample_project)

    assert "Vehicle_0 <|-- Car_1" in result


def test_diagram_contains_associations(sample_project):
    """Verify that class associations are represented."""

    generator = ClassDiagramGenerator()

    result = generator.generate_diagram(sample_project)

    assert "Car_1 --> Engine_2 : uses" in result


def test_diagram_is_saved_to_file(sample_project, tmp_path):
    """Verify that the generated diagram is saved."""

    output_file = tmp_path / "diagrams" / "class_diagram.mmd"

    generator = ClassDiagramGenerator()

    result = generator.generate_diagram(
        sample_project,
        output_file
    )

    assert output_file.exists()
    assert output_file.read_text(encoding="utf-8") == result


def test_empty_project_generates_valid_diagram(tmp_path):
    """Verify that empty projects are handled."""

    generator = ClassDiagramGenerator()

    result = generator.generate_diagram({
        "modules": []
    })

    assert result == "classDiagram\n"


def test_duplicate_class_names_use_unique_identifiers():
    """Verify that duplicate class names do not share identifiers."""

    project = {
        "modules": [
            {
                "name": "module_a",
                "path": "module_a.py",
                "classes": [
                    {
                        "name": "Student",
                        "attributes": [],
                        "methods": [],
                        "inheritance": []
                    }
                ],
                "associations": []
            },
            {
                "name": "module_b",
                "path": "module_b.py",
                "classes": [
                    {
                        "name": "Student",
                        "attributes": [],
                        "methods": [],
                        "inheritance": []
                    }
                ],
                "associations": []
            }
        ]
    }

    generator = ClassDiagramGenerator()

    result = generator.generate_diagram(project)

    assert "class Student_0" in result
    assert "class Student_1" in result
