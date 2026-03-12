import git
import sys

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

if __name__ == "__main__":
    # Test it
    print(get_staged_diff())
