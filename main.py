
"""
CodeLens Lite
GitHub Repository Analyzer & Refactoring Advisor

Application entry point.
"""

from codelens.cli.commands import run_cli
from codelens.git_ops.repository_info import RepositoryInfo


def main():
    """Start the CodeLens Lite application."""

    repository_path = run_cli()

    info = RepositoryInfo.get_info(repository_path)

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


    print("\nRepository is ready for analysis!")
    print("Development is in progress...\n")


if __name__ == "__main__":
    main()
