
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

    return parser


def run_cli():
    """Read command-line arguments and clone the repository."""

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

        return repository_path

    except (ValueError, FileExistsError, RuntimeError) as error:
        parser.error(str(error))
