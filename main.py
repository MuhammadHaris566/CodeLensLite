
"""
CodeLens Lite
GitHub Repository Analyzer & Refactoring Advisor

Application entry point.
"""

from codelens.cli.commands import run_cli
from codelens.git_ops.repository_info import RepositoryInfo
from codelens.parser.project_parser import ProjectParser
from codelens.uml.class_diagram import ClassDiagramGenerator
from codelens.uml.dependency_diagram import DependencyDiagramGenerator


def main():
    """Start the CodeLens Lite application."""

    # Process the GitHub repository.
    repository_path = run_cli()

    # Retrieve repository information.
    info = RepositoryInfo.get_info(repository_path)

    # Parse the repository's Python source code.
    project_parser = ProjectParser()
    project_data = project_parser.parse_project(repository_path)

    # Calculate Python code statistics.
    total_classes = sum(
        len(module["classes"])
        for module in project_data["modules"]
    )

    total_functions = sum(
        len(module["functions"])
        for module in project_data["modules"]
    )

    total_methods = sum(
        len(class_data["methods"])
        for module in project_data["modules"]
        for class_data in module["classes"]
    )

    total_imports = sum(
        len(module["imports"])
        for module in project_data["modules"]
    )

    # Generate the class diagram automatically.
    diagram_generator = ClassDiagramGenerator()

    diagram_path = "output/diagrams/class_diagram.mmd"

    diagram_generator.generate_diagram(
        project_data,
        diagram_path
    )

    dependency_generator = DependencyDiagramGenerator()
    dependency_path = "output/diagrams/dependency_diagram.mmd"
    dependency_generator.generate_diagram(project_data, dependency_path)

    total_associations = sum(
        len(module.get("associations", []))
        for module in project_data["modules"]
    )

    # Display application results.
    print("\n" + "=" * 50)
    print("             CodeLens Lite")
    print("=" * 50)

    print("\nRepository Information")
    print("-" * 50)

    print(f"Repository Name: {info['name']}")
    print(f"Current Branch: {info['branch']}")
    print(f"Total Commits: {info['total_commits']}")
    print(f"Tracked Files: {info['total_files']}")
    print(f"Repository Path: {info['path']}")

    print("\nRepository Metadata")
    print("-" * 50)

    print(f"Remote URL: {info['remote_url'] or 'Not configured'}")
    print(f"Latest Commit Hash: {info['latest_commit_hash'] or 'Not available'}")
    print(f"Latest Commit Message: {info['latest_commit_message'] or 'Not available'}")
    print(f"Latest Commit Author: {info['latest_commit_author'] or 'Not available'}")
    print(f"Latest Commit Date: {info['latest_commit_date'] or 'Not available'}")

    print("\nGit Working Tree Status")
    print("-" * 50)

    print(f"Status: {info['working_tree_status']}")
    print(f"Staged Changes: {info['staged_changes']}")
    print(f"Unstaged Changes: {info['unstaged_changes']}")
    print(f"Untracked Files: {info['untracked_files']}")

    print("\nPython Code Analysis")
    print("-" * 50)

    print(f"Python Modules: {project_data['total_modules']}")
    print(f"Classes: {total_classes}")
    print(f"Standalone Functions: {total_functions}")
    print(f"Methods: {total_methods}")
    print(f"Imports: {total_imports}")
    print(f"Class Associations: {total_associations}")
    print(f"Parsing Errors: {project_data['total_errors']}")

    if project_data["errors"]:
        print("\nFiles with Parsing Errors:")

        for error in project_data["errors"]:
            print(f"- {error['file']}: {error['error']}")

    print("\nClass Diagram")
    print("-" * 50)

    print("Class diagram generated successfully!")
    print(f"Diagram Location: {diagram_path}")
    print("Dependency diagram generated successfully!")
    print(f"Dependency Diagram: {dependency_path}")

    print("\nRepository analysis completed successfully!\n")


if __name__ == "__main__":
    main()
