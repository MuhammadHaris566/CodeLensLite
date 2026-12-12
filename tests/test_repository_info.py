
import pytest
from git import Repo

from codelens.git_ops.repository_info import RepositoryInfo


def create_test_repository(path):
    """Create a temporary Git repository for testing."""

    repo = Repo.init(path)

    test_file = path / "example.py"
    test_file.write_text("print('Hello World')", encoding="utf-8")

    repo.index.add(["example.py"])
    repo.index.commit("Initial commit")

    return repo

def test_repository_detects_remote_url(tmp_path):
    """Verify that the configured remote URL is retrieved."""

    repository_path = tmp_path / "remote_repository"
    repository_path.mkdir()

    repo = create_test_repository(repository_path)

    expected_url = "https://github.com/octocat/Hello-World.git"

    repo.create_remote("origin", expected_url)

    info = RepositoryInfo.get_info(repository_path)

    assert info["remote_url"] == expected_url

def test_repository_information(tmp_path):
    """Verify that repository details are retrieved correctly."""

    repository_path = tmp_path / "test_repository"
    repository_path.mkdir()

    create_test_repository(repository_path)

    info = RepositoryInfo.get_info(repository_path)

    assert info["name"] == "test_repository"
    assert info["branch"] in ("master", "main")
    assert info["total_commits"] == 1
    assert info["total_files"] == 1
    assert info["path"] == str(repository_path.resolve())
    assert info["working_tree_status"] == "Clean"
    assert info["staged_changes"] == 0
    assert info["unstaged_changes"] == 0
    assert info["untracked_files"] == 0

    assert info["remote_url"] is None
    assert len(info["latest_commit_hash"]) == 40
    assert info["latest_commit_message"] == "Initial commit"
    assert info["latest_commit_author"] is not None
    assert info["latest_commit_date"] is not None

def test_nonexistent_repository():
    """Verify that missing directories raise an error."""

    with pytest.raises(FileNotFoundError):
        RepositoryInfo.get_info("nonexistent_repository")


def test_invalid_git_repository(tmp_path):
    """Verify that a normal directory is rejected."""

    normal_directory = tmp_path / "normal_folder"
    normal_directory.mkdir()

    with pytest.raises(ValueError, match="Invalid Git repository"):
        RepositoryInfo.get_info(normal_directory)


def test_repository_detects_unstaged_changes(tmp_path):
    """Verify that modified tracked files are detected."""

    repository_path = tmp_path / "modified_repository"
    repository_path.mkdir()

    create_test_repository(repository_path)

    # Modify an existing tracked file.
    test_file = repository_path / "example.py"
    test_file.write_text(
        "print('Modified Hello World')",
        encoding="utf-8"
    )

    info = RepositoryInfo.get_info(repository_path)

    assert info["working_tree_status"] == "Modified"
    assert info["unstaged_changes"] == 1
    assert info["staged_changes"] == 0
    assert info["untracked_files"] == 0


def test_repository_detects_staged_changes(tmp_path):
    """Verify that staged modifications are detected."""

    repository_path = tmp_path / "staged_repository"
    repository_path.mkdir()

    repo = create_test_repository(repository_path)

    # Modify an existing tracked file.
    test_file = repository_path / "example.py"
    test_file.write_text(
        "print('Staged Hello World')",
        encoding="utf-8"
    )

    # Stage the modification.
    repo.index.add(["example.py"])

    info = RepositoryInfo.get_info(repository_path)

    assert info["working_tree_status"] == "Modified"
    assert info["staged_changes"] == 1
    assert info["unstaged_changes"] == 0
    assert info["untracked_files"] == 0


def test_repository_detects_untracked_files(tmp_path):
    """Verify that newly created untracked files are detected."""

    repository_path = tmp_path / "untracked_repository"
    repository_path.mkdir()

    create_test_repository(repository_path)

    # Create a new file without adding it to Git.
    new_file = repository_path / "new_file.py"
    new_file.write_text(
        "print('New file')",
        encoding="utf-8"
    )

    info = RepositoryInfo.get_info(repository_path)

    assert info["working_tree_status"] == "Modified"
    assert info["staged_changes"] == 0
    assert info["unstaged_changes"] == 0
    assert info["untracked_files"] == 1


def test_repository_without_commits(tmp_path):
    """Verify that repositories without commits are handled."""

    repository_path = tmp_path / "empty_repository"
    repository_path.mkdir()

    Repo.init(repository_path)

    info = RepositoryInfo.get_info(repository_path)

    assert info["name"] == "empty_repository"
    assert info["total_commits"] == 0
    assert info["total_files"] == 0
    assert info["working_tree_status"] == "Clean"
    assert info["staged_changes"] == 0
    assert info["unstaged_changes"] == 0
    assert info["untracked_files"] == 0

    assert info["remote_url"] is None
    assert info["latest_commit_hash"] is None
    assert info["latest_commit_message"] is None
    assert info["latest_commit_author"] is None
    assert info["latest_commit_date"] is None
