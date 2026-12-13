
"""
Command Line Interface

Handles repository operations, analysis, and refactoring commands.
"""

import argparse
import shutil
from pathlib import Path

from codelens.git_ops.repo_manager import RepositoryManager
from codelens.refactor.refactoring_service import RefactoringService


def create_parser():
    """Create and configure the command-line argument parser."""

    parser = argparse.ArgumentParser(
        prog="CodeLens Lite",
        description="GitHub Repository Analyzer & Refactoring Advisor"
    )

    parser.add_argument(
        "repository_url",
        help="GitHub repository URL to analyze"
    )

    parser.add_argument(
        "--pull",
        action="store_true",
        help="Pull the latest changes from the remote repository"
    )

    parser.add_argument(
        "--list-branches",
        action="store_true",
        help="List all local repository branches"
    )

    parser.add_argument(
        "--rename",
        nargs=2,
        metavar=("OLD_NAME", "NEW_NAME"),
        help="Rename a variable, function, class, or attribute"
    )

    parser.add_argument(
        "--extract-method",
        nargs=4,
        metavar=("FUNCTION", "START_LINE", "END_LINE", "NEW_NAME"),
        help="Extract selected lines into a new method"
    )

    parser.add_argument(
        "--file",
        help="Python file path relative to the repository root"
    )

    parser.add_argument(
        "--undo",
        action="store_true",
        help="Undo the most recent CLI refactoring for the specified file"
    )

    return parser


def run_cli():
    """Read arguments and perform repository operations."""

    parser = create_parser()
    args = parser.parse_args()

    if (args.rename or args.extract_method or args.undo) and not args.file:
        parser.error("--file is required when using a refactoring command")

    if args.rename and args.extract_method:
        parser.error("Choose only one refactoring operation at a time")

    repository_manager = RepositoryManager()

    try:
        repository_path = repository_manager.clone_repository(
            args.repository_url
        )

        print("\nRepository processed successfully!")
        print(f"Repository URL: {args.repository_url}")
        print(f"Local Path: {repository_path}")

        if args.pull:
            repository_manager.pull_repository(repository_path)
            print("\nRepository updated successfully!")

        if args.list_branches:
            branches = repository_manager.list_branches(repository_path)

            print("\nAvailable Branches:")
            for branch in branches:
                print(f"- {branch}")

        if args.rename or args.extract_method:
            target_file = Path(repository_path) / args.file

            if not target_file.is_file():
                parser.error(f"Python file not found: {target_file}")

            backup_file = target_file.with_name(
                target_file.name + ".codelens-backup"
            )

            if args.undo:
                if not backup_file.is_file():
                    parser.error("No previous CLI refactoring backup found.")

                shutil.copy2(backup_file, target_file)
                backup_file.unlink()

                print("\nRefactoring undone successfully!")
                print(f"Restored file: {target_file}")

                return repository_path

            shutil.copy2(target_file, backup_file)

            service = RefactoringService()

            if args.rename:
                old_name, new_name = args.rename

                result = service.rename(
                    str(target_file),
                    old_name,
                    new_name
                )

            else:
                function, start, end, new_name = args.extract_method

                try:
                    start = int(start)
                    end = int(end)
                except ValueError:
                    parser.error("Start and end lines must be integers")

                result = service.extract_method(
                    str(target_file),
                    function,
                    start,
                    end,
                    new_name
                )

            print("\nRefactoring completed successfully!")
            print(result)

            print("\nBefore/After Metrics:")
            print(result["metrics_comparison"])

            print("\nTo undo this operation, run the same command "
                "with --file and --undo.")

        return repository_path

    except (
        ValueError,
        FileExistsError,
        FileNotFoundError,
        RuntimeError
    ) as error:
        parser.error(str(error))

if __name__ == "__main__":
    run_cli()