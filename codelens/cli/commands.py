
"""
Command Line Interface

Handles user commands and repository operations.
"""

import argparse

from codelens.git_ops.repo_manager import RepositoryManager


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

    return parser


def run_cli():
    """Read command-line arguments and perform repository operations."""

    parser = create_parser()
    args = parser.parse_args()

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
            branches = repository_manager.list_branches(
                repository_path
            )

            print("\nAvailable Branches:")

            for branch in branches:
                print(f"- {branch}")

        return repository_path

    except (
        ValueError,
        FileExistsError,
        FileNotFoundError,
        RuntimeError
    ) as error:
        parser.error(str(error))
