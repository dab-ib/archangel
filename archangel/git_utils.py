import sys
import os
import re


def _load_git_module():
    try:
        import git
        return git
    except ModuleNotFoundError:
        print("Error: GitPython is not installed.")
        sys.exit(1)

def format_diff_with_line_numbers(diff_text: str) -> str:
    """
    Annotates a git diff with line numbers for the target file.
    This helps LLMs to identify the exact line of an issue.
    """
    lines = diff_text.splitlines()
    annotated_lines = []
    current_line = 0
    
    for line in lines:
        # Detect file header
        if line.startswith("+++ b/"):
            annotated_lines.append(line)
            current_line = 0
            continue
        
        # Hunk header
        hunk_match = re.match(r'^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@', line)
        if hunk_match:
            annotated_lines.append(line)
            current_line = int(hunk_match.group(1))
            continue
            
        # Content lines
        if line.startswith("+") and not line.startswith("+++"):
            annotated_lines.append(f"{current_line:4d}: {line}")
            current_line += 1
        elif line.startswith("-") and not line.startswith("---"):
            annotated_lines.append(f"    : {line}")
        elif line.startswith(" "):
            annotated_lines.append(f"{current_line:4d}: {line}")
            current_line += 1
        else:
            annotated_lines.append(line)
            
    return "\n".join(annotated_lines)

def get_repo_root():
    """
    Returns the repository root path.
    """
    git = _load_git_module()
    try:
        repo = git.Repo(search_parent_directories=True)
        return repo.working_dir
    except git.InvalidGitRepositoryError:
        return None

def get_hooks_dir():
    """
    Returns the git hooks directory.
    """
    git = _load_git_module()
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
    git = _load_git_module()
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

def split_diff_into_review_units(diff_text: str, max_files: int = None, max_hunks: int = None):
    """
    Splits a diff into review-sized units.
    Each unit contains a single file hunk plus the file headers needed to keep it valid.
    """
    if not diff_text.strip():
        return []

    file_patches = []
    current_patch = None
    current_hunk = None

    def finalize_hunk():
        nonlocal current_hunk, current_patch
        if current_patch is not None and current_hunk is not None:
            current_patch["hunks"].append(current_hunk)
            current_hunk = None

    def finalize_patch():
        nonlocal current_patch
        if current_patch is not None:
            finalize_hunk()
            file_patches.append(current_patch)
            current_patch = None

    for line in diff_text.splitlines():
        if line.startswith("diff --git "):
            finalize_patch()
            current_patch = {
                "header": [line],
                "file": None,
                "hunks": [],
            }
            continue

        if current_patch is None:
            continue

        if line.startswith("@@ "):
            finalize_hunk()
            current_hunk = {
                "header": line,
                "lines": [],
            }
            continue

        if current_hunk is not None:
            current_hunk["lines"].append(line)
            continue

        current_patch["header"].append(line)
        if line.startswith("+++ b/"):
            current_patch["file"] = line[6:]

    finalize_patch()

    review_units = []
    processed_hunks = 0

    for patch in file_patches[:max_files]:
        file_path = patch["file"] or "unknown"
        for hunk_index, hunk in enumerate(patch["hunks"], start=1):
            if max_hunks is not None and processed_hunks >= max_hunks:
                return review_units

            unit_diff = "\n".join(patch["header"] + [hunk["header"], *hunk["lines"]])
            review_units.append({
                "file": file_path,
                "hunk_index": hunk_index,
                "display_name": f"{file_path}#{hunk_index}",
                "diff": unit_diff,
            })
            processed_hunks += 1

    return review_units

def get_staged_files():
    """
    Returns a list of staged files.
    """
    git = _load_git_module()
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
    git = _load_git_module()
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
