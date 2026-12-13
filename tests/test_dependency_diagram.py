
from codelens.uml.dependency_diagram import DependencyDiagramGenerator


def test_internal_module_dependency():
    project_data = {
        "modules": [
            {
                "path": "codelens/cli/commands.py",
                "imports": [
                    {
                        "module": "codelens.git_ops.repo_manager",
                        "name": "RepositoryManager",
                    }
                ],
            },
            {
                "path": "codelens/git_ops/repo_manager.py",
                "imports": [],
            },
        ]
    }

    diagram = DependencyDiagramGenerator().generate_diagram(project_data)

    assert (
        "module_codelens_cli_commands "
        "--> module_codelens_git_ops_repo_manager"
    ) in diagram


def test_from_import_dependency():
    project_data = {
        "modules": [
            {
                "path": "codelens/main.py",
                "imports": [
                    {
                        "module": "codelens.parser.python_parser",
                        "name": "PythonParser",
                    }
                ],
            },
            {
                "path": "codelens/parser/python_parser.py",
                "imports": [],
            },
        ]
    }

    diagram = DependencyDiagramGenerator().generate_diagram(project_data)

    assert (
        "module_codelens_main "
        "--> module_codelens_parser_python_parser"
    ) in diagram


def test_external_import_is_ignored():
    project_data = {
        "modules": [
            {
                "path": "main.py",
                "imports": [
                    {"module": "argparse", "name": None},
                    {"module": "os", "name": None},
                ],
            }
        ]
    }

    diagram = DependencyDiagramGenerator().generate_diagram(project_data)

    assert "argparse" not in diagram
    assert "os" not in diagram
    assert "-->" not in diagram


def test_empty_project():
    project_data = {"modules": []}

    diagram = DependencyDiagramGenerator().generate_diagram(project_data)

    assert diagram == "flowchart TD\n"


def test_dependency_diagram_is_saved(tmp_path):
    project_data = {
        "modules": [
            {
                "path": "main.py",
                "imports": [],
            }
        ]
    }

    output_file = tmp_path / "diagrams" / "dependency_diagram.mmd"

    diagram = DependencyDiagramGenerator().generate_diagram(
        project_data,
        output_file,
    )

    assert output_file.exists()
    assert output_file.read_text(encoding="utf-8") == diagram
