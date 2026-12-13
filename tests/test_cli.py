
from unittest.mock import patch

from codelens.cli.commands import run_cli


def test_cli_receives_repository_url():
    """Verify that CLI receives and processes a repository URL."""

    test_url = "https://github.com/octocat/Hello-World"
    expected_path = "output/repositories/Hello-World"

    with patch("sys.argv", ["main.py", test_url]):
        with patch(
            "codelens.cli.commands.RepositoryManager"
        ) as mock_manager:

            mock_manager.return_value.clone_repository.return_value = (
                expected_path
            )

            result = run_cli()

    assert str(result).replace("\\", "/") == expected_path


def test_cli_rejects_invalid_url():
    """Verify that invalid repository URLs are rejected."""

    test_url = "https://example.com/test"

    with patch("sys.argv", ["main.py", test_url]):
        with patch(
            "codelens.cli.commands.RepositoryManager"
        ) as mock_manager:

            mock_manager.return_value.clone_repository.side_effect = (
                ValueError("Invalid GitHub repository URL.")
            )

            try:
                run_cli()
                assert False, "Expected SystemExit was not raised."

            except SystemExit as error:
                assert error.code == 2


def test_cli_pulls_repository():
    """Verify that CLI pulls repository updates when requested."""

    test_url = "https://github.com/octocat/Hello-World"
    expected_path = "output/repositories/Hello-World"

    with patch(
        "sys.argv",
        ["main.py", test_url, "--pull"]
    ):
        with patch(
            "codelens.cli.commands.RepositoryManager"
        ) as mock_manager:

            mock_manager.return_value.clone_repository.return_value = (
                expected_path
            )

            result = run_cli()

            mock_manager.return_value.pull_repository.assert_called_once_with(
                expected_path
            )

    assert str(result).replace("\\", "/") == expected_path


def test_cli_lists_repository_branches():
    """Verify that CLI lists repository branches when requested."""

    test_url = "https://github.com/octocat/Hello-World"
    expected_path = "output/repositories/Hello-World"

    with patch(
        "sys.argv",
        ["main.py", test_url, "--list-branches"]
    ):
        with patch(
            "codelens.cli.commands.RepositoryManager"
        ) as mock_manager:

            mock_manager.return_value.clone_repository.return_value = (
                expected_path
            )

            mock_manager.return_value.list_branches.return_value = [
                "main",
                "develop"
            ]

            result = run_cli()

            mock_manager.return_value.list_branches.assert_called_once_with(
                expected_path
            )

    assert str(result).replace("\\", "/") == expected_path
