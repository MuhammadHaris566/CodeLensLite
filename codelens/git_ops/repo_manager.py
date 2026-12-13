
"""
Repository Manager

Handles GitHub repository URL validation,
cloning, and local repository management.
"""

import re
import shutil
from pathlib import Path

from git import (
    Repo,
    GitCommandError,
    InvalidGitRepositoryError,
    GitCommandNotFound,
)


class RepositoryManager:
    """Manages GitHub repository operations."""

    def __init__(self, storage_dir="output/repositories"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def validate_url(url):
        """Check whether the URL follows a GitHub repository format."""

        pattern = (
            r"^https://github\.com/"
            r"[A-Za-z0-9_.-]+/"
            r"[A-Za-z0-9_.-]+"
            r"(?:\.git)?/?$"
        )

        return bool(re.match(pattern, url.strip()))

    @staticmethod
    def get_repository_name(url):
        """Extract the repository name from its URL."""

        clean_url = url.strip().rstrip("/")
        name = clean_url.split("/")[-1]

        if name.endswith(".git"):
            name = name[:-4]

        return name

    def clone_repository(self, url):
        """Clone a GitHub repository to the local storage directory."""

        if not self.validate_url(url):
            raise ValueError("Invalid GitHub repository URL.")

        repository_name = self.get_repository_name(url)
        destination = self.storage_dir / repository_name

        if destination.exists():
            try:
                Repo(destination)
                return destination
            except InvalidGitRepositoryError:
                raise FileExistsError(
                    f"A non-Git folder already exists: {destination}"
                )

        try:
            Repo.clone_from(url, destination)
            return destination

        except (GitCommandError, GitCommandNotFound) as error:
            if destination.exists():
                shutil.rmtree(destination, ignore_errors=True)

            raise RuntimeError(
                f"Repository cloning failed: {error}"
            ) from error

    def list_branches(self, repository_path):
        """Return the names of all local branches."""

        path = Path(repository_path)

        if not path.exists() or not path.is_dir():
            raise FileNotFoundError(
                f"Repository directory not found: {path}"
            )

        try:
            repo = Repo(path)

            if repo.bare:
                raise ValueError("The repository is empty or bare.")

            return [branch.name for branch in repo.branches]

        except InvalidGitRepositoryError as error:
            raise ValueError(
                f"Invalid Git repository: {path}"
            ) from error


    def pull_repository(self, repository_path):
        """Pull the latest changes from the origin remote."""

        path = Path(repository_path)

        if not path.exists() or not path.is_dir():
            raise FileNotFoundError(
                f"Repository directory not found: {path}"
            )

        try:
            repo = Repo(path)

            if repo.bare:
                raise ValueError("The repository is empty or bare.")

            if not repo.remotes:
                raise ValueError(
                    "No remote repository is configured."
                )

            origin = next(
                (
                    remote for remote in repo.remotes
                    if remote.name == "origin"
                ),
                None
            )

            if origin is None:
                raise ValueError(
                    "No 'origin' remote is configured."
                )

            origin.pull()

            return True

        except InvalidGitRepositoryError as error:
            raise ValueError(
                f"Invalid Git repository: {path}"
            ) from error

        except (GitCommandError, GitCommandNotFound) as error:
            raise RuntimeError(
                f"Repository update failed: {error}"
            ) from error