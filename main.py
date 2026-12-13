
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
from codelens.analyzer.smell_detector import SmellDetector
from codelens.report.html_report import HTMLReportGenerator
from codelens.analyzer.metrics_calculator import MetricsCalculator


def main():
    """Start the CodeLens Lite application."""

    # Process the GitHub repository.
    repository_path = run_cli()

    # Retrieve repository information.
    info = RepositoryInfo.get_info(repository_path)

    # Parse the repository's Python source code.
    project_parser = ProjectParser()
    project_data = project_parser.parse_project(repository_path)

    # Detect code smells in the repository.
    smell_detector = SmellDetector()
    detected_smells = smell_detector.analyze(project_data)

    # Calculate code quality metrics.
    metrics_calculator = MetricsCalculator()
    metrics = metrics_calculator.calculate(project_data)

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

    # Prepare data for the HTML quality report.
    report_data = {
        "repository": {
            "name": info["name"],
            "url": info["remote_url"],
            "branch": info["branch"],
        },
        "metrics": {
            "loc": metrics["loc"],
            "classes": metrics["classes"],
            "methods": metrics["methods"],
            "coupling": metrics["coupling"],
            "module_coupling": metrics["module_coupling"],
            "cyclomatic_complexity": metrics["cyclomatic_complexity"],
        },
        "smells": detected_smells,
        "diagrams": [
            {
                "name": "Class Diagram",
                "path": diagram_path,
            },
            {
                "name": "Dependency Diagram",
                "path": dependency_path,
            },
        ],
    }

    # Generate the HTML quality report.
    report_generator = HTMLReportGenerator()

    report_path = "output/reports/code_quality_report.html"

    report_generator.generate_report(
        report_data,
        report_path
    )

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
    print("\nCode Quality Metrics")
    print("-" * 50)

    print(f"Lines of Code (LOC): {metrics['loc']}")
    print(f"Total Classes: {metrics['classes']}")
    print(f"Total Methods: {metrics['methods']}")
    print(f"Total Internal Coupling: {metrics['coupling']}")
    print("\nInternal Coupling (Per Module)")
    print("-" * 50)

    if metrics["module_coupling"]:
        for module, coupling in metrics["module_coupling"].items():
            print(f"{module}: {coupling}")
    else:
        print("No module dependencies found.")

    print("\nCyclomatic Complexity (Per Method)")
    print("-" * 50)

    if metrics["cyclomatic_complexity"]:
        for function, complexity in metrics["cyclomatic_complexity"].items():
            print(f"{function}: {complexity}")
    else:
        print("No functions or methods found.")

    print("\nCode Smell Analysis")
    print("-" * 50)

    print(f"Total Code Smells: {len(detected_smells)}")

    if detected_smells:
        for index, smell in enumerate(detected_smells, start=1):
            print(f"\n{index}. {smell['name']}")
            print(f"   Severity: {smell['severity']}")
            print(f"   File: {smell['file']}")

            if smell["line"] is not None:
                print(f"   Line: {smell['line']}")

            print(f"   Description: {smell['description']}")
            print(f"   Recommendation: {smell['recommendation']}")
    else:
        print("No code smells detected.")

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
    print("HTML quality report generated successfully!")
    print(f"Report Location: {report_path}")

    print("\nRepository analysis completed successfully!\n")


if __name__ == "__main__":
    main()
