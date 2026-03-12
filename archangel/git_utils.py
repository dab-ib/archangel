import git
import sys
import os

def get_repo_root():
    """
    Returns the repository root path.
    """
    try:
        repo = git.Repo(search_parent_directories=True)
        return repo.working_dir
    except git.InvalidGitRepositoryError:
        return None

def get_hooks_dir():
    """
    Returns the git hooks directory.
    """
    try:
        repo = git.Repo(search_parent_directories=True)
        # Check if core.hooksPath is set
        try:
            hooks_path = repo.git.config("--get", "core.hooksPath")
            # If relative path, make it absolute based on repo working dir
            if not os.path.isabs(hooks_path):
                hooks_path = os.path.join(repo.working_dir, hooks_path)
            return hooks_path
        except git.GitCommandError:
            # core.hooksPath is not set, use default .git/hooks
            return os.path.join(repo.git_dir, "hooks")
    except git.InvalidGitRepositoryError:
        return None

def get_staged_diff():
    """
    Returns the staged diff (git diff --cached).
    """
    try:
        repo = git.Repo(search_parent_directories=True)
        # Check if there are staged changes
        staged_diff = repo.git.diff("--cached")
        return staged_diff
    except git.InvalidGitRepositoryError:
        print("Error: Not a git repository.")
        sys.exit(1)
    except Exception as e:
        print(f"Error extracting git diff: {e}")
        sys.exit(1)

def get_staged_files():
    """
    Returns a list of staged files.
    """
    try:
        repo = git.Repo(search_parent_directories=True)
        # Get list of staged files
        staged_files = [item.a_path for item in repo.index.diff("HEAD")]
        return staged_files
    except git.InvalidGitRepositoryError:
        return []
    except Exception:
        # Fallback if HEAD doesn't exist (initial commit)
        try:
            repo = git.Repo(search_parent_directories=True)
            staged_files = [item.a_path for item in repo.index.diff(None, staged=True)]
            return staged_files
        except Exception:
            return []

def commit_changes(message: str):
    """
    Commits staged changes with the given message.
    """
    try:
        repo = git.Repo(search_parent_directories=True)
        repo.index.commit(message)
        return True
    except Exception as e:
        print(f"Error committing changes: {e}")
        return False

if __name__ == "__main__":
    # Test it
    print(get_staged_diff())
