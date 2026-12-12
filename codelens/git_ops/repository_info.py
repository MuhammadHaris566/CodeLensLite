
"""
Repository Information

Retrieves useful information about a local Git repository.
"""

from pathlib import Path

from git import Repo, InvalidGitRepositoryError


class RepositoryInfo:
    """Retrieves information about a Git repository."""

    @staticmethod
    def get_info(repository_path):
        """Return basic information about a local repository."""

        path = Path(repository_path)

        if not path.exists() or not path.is_dir():
            raise FileNotFoundError(
                f"Repository directory not found: {path}"
            )

        try:
            repo = Repo(path)

            if repo.bare:
                raise ValueError("The repository is empty or bare.")

            # Get the current branch name.
            try:
                branch = repo.active_branch.name
            except TypeError:
                branch = "Detached HEAD"

            # Count repository commits.
            if repo.head.is_valid():
                total_commits = sum(
            1 for _ in repo.iter_commits()
            )
            else:
                total_commits = 0


            # Get remote repository URL.
            remote_url = None

            if repo.remotes:
                origin = next(
                    (remote for remote in repo.remotes if remote.name == "origin"),
                    repo.remotes[0]
                )
                remote_url = origin.url

            # Get latest commit information.
            latest_commit_hash = None
            latest_commit_message = None
            latest_commit_author = None
            latest_commit_date = None

            if total_commits > 0:
                latest_commit = repo.head.commit

                latest_commit_hash = latest_commit.hexsha
                latest_commit_message = latest_commit.message.strip()
                latest_commit_author = latest_commit.author.name
                latest_commit_date = latest_commit.committed_datetime.isoformat()


            # Count tracked files.
            tracked_files = repo.git.ls_files().splitlines()


            # Check staged, unstaged, and untracked changes.
            if total_commits == 0:
                staged_changes = len(repo.index.entries)
            else:
                staged_changes = len(repo.index.diff("HEAD"))

            unstaged_changes = len(repo.index.diff(None))
            untracked_files = len(repo.untracked_files)


            working_tree_status = (
                "Modified"
                if repo.is_dirty(untracked_files=True)
                else "Clean"
            )

            return {
                "name": path.name,
                "path": str(path.resolve()),
                "branch": branch,
                "total_commits": total_commits,
                "remote_url": remote_url,
                "latest_commit_hash": latest_commit_hash,
                "latest_commit_message": latest_commit_message,
                "latest_commit_author": latest_commit_author,
                "latest_commit_date": latest_commit_date,
                "total_files": len(tracked_files),
                "working_tree_status": working_tree_status,
                "staged_changes": staged_changes,
                "unstaged_changes": unstaged_changes,
                "untracked_files": untracked_files
            }

        except InvalidGitRepositoryError as error:
            raise ValueError(
                f"Invalid Git repository: {path}"
            ) from error
