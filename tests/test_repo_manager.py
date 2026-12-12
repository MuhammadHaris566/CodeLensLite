import pytest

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
