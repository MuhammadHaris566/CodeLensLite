import pytest
from git import Repo
from unittest.mock import patch
from git import GitCommandError

from codelens.git_ops.repo_manager import RepositoryManager


def test_valid_github_url():
    assert RepositoryManager.validate_url(
        "https://github.com/octocat/Hello-World"
    ) is True


def test_valid_github_url_with_git_extension():
    assert RepositoryManager.validate_url(
        "https://github.com/octocat/Hello-World.git"
    ) is True


def test_invalid_github_url():
    assert RepositoryManager.validate_url(
        "https://example.com/test"
    ) is False


def test_invalid_url_without_repository():
    assert RepositoryManager.validate_url(
        "https://github.com/octocat"
    ) is False


def test_repository_name_extraction():
    assert RepositoryManager.get_repository_name(
        "https://github.com/octocat/Hello-World"
    ) == "Hello-World"


def test_repository_name_with_git_extension():
    assert RepositoryManager.get_repository_name(
        "https://github.com/octocat/Hello-World.git"
    ) == "Hello-World"


def test_storage_directory_creation(tmp_path):
    storage = tmp_path / "repositories"

    manager = RepositoryManager(storage_dir=storage)

    assert storage.exists()
    assert storage.is_dir()

def test_list_repository_branches(tmp_path):
    """Verify that all local repository branches are listed."""

    repository_path = tmp_path / "branch_repository"
    repository_path.mkdir()

    repo = Repo.init(repository_path)

    test_file = repository_path / "example.py"
    test_file.write_text(
        "print('Hello World')",
        encoding="utf-8"
    )

    repo.index.add(["example.py"])
    repo.index.commit("Initial commit")

    repo.create_head("develop")

    manager = RepositoryManager()

    branches = manager.list_branches(repository_path)

    assert "develop" in branches
    assert repo.active_branch.name in branches

def test_pull_repository_updates(tmp_path):
    """Verify that the repository pulls updates from its remote."""

    remote_path = tmp_path / "remote"
    local_path = tmp_path / "local"

    remote = Repo.init(remote_path, bare=True)

    working_path = tmp_path / "working"
    working = Repo.init(working_path)

    test_file = working_path / "example.py"
    test_file.write_text(
        "print('Initial version')",
        encoding="utf-8"
    )

    working.index.add(["example.py"])
    working.index.commit("Initial commit")

    working.create_remote("origin", str(remote_path))
    working.git.push("--set-upstream", "origin", "HEAD")

    Repo.clone_from(str(remote_path), local_path)

    # Add a second commit to the remote repository.
    test_file.write_text(
        "print('Updated version')",
        encoding="utf-8"
    )

    working.index.add(["example.py"])
    working.index.commit("Second commit")
    working.git.push()

    manager = RepositoryManager()

    manager.pull_repository(local_path)

    assert Repo(local_path).head.commit.message.strip() == "Second commit"

def test_pull_repository_without_remote(tmp_path):
    """Verify that pulling without a remote raises an error."""

    repository_path = tmp_path / "no_remote"
    repository_path.mkdir()

    repo = Repo.init(repository_path)

    test_file = repository_path / "example.py"
    test_file.write_text("print('Hello')", encoding="utf-8")

    repo.index.add(["example.py"])
    repo.index.commit("Initial commit")

    manager = RepositoryManager()

    with pytest.raises(
        ValueError,
        match="No remote repository is configured."
    ):
        manager.pull_repository(repository_path)

def test_list_branches_rejects_invalid_repository(tmp_path):
    """Verify that a normal directory is rejected."""

    normal_directory = tmp_path / "normal_folder"
    normal_directory.mkdir()

    manager = RepositoryManager()

    with pytest.raises(
        ValueError,
        match="Invalid Git repository"
    ):
        manager.list_branches(normal_directory)

def test_clone_repository_handles_git_error(tmp_path):
    """Verify that Git cloning errors are handled gracefully."""

    manager = RepositoryManager(storage_dir=tmp_path)

    test_url = "https://github.com/octocat/Private-Repository"

    with patch(
        "codelens.git_ops.repo_manager.Repo.clone_from"
    ) as mock_clone:

        mock_clone.side_effect = GitCommandError(
            "clone",
            128,
            stderr="Repository not found or access denied."
        )

        with pytest.raises(
            RuntimeError,
            match="Repository cloning failed"
        ):
            manager.clone_repository(test_url)

def test_pull_repository_handles_git_error(tmp_path):
    """Verify that Git pull errors are handled gracefully."""

    repository_path = tmp_path / "pull_error_repository"
    repository_path.mkdir()

    repo = Repo.init(repository_path)

    test_file = repository_path / "example.py"
    test_file.write_text("print('Hello')", encoding="utf-8")

    repo.index.add(["example.py"])
    repo.index.commit("Initial commit")

    repo.create_remote("origin", "https://github.com/example/test.git")

    manager = RepositoryManager()

    with patch(
        "git.Remote.pull",
        side_effect=GitCommandError(
            "pull",
            128,
            stderr="Network connection failed."
        )
    ):
        with pytest.raises(
            RuntimeError,
            match="Repository update failed"
        ):
            manager.pull_repository(repository_path)