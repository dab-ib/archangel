import os
import stat
from pathlib import Path
from archangel.git_utils import get_repo_root

HOOK_START_MARKER = "# ARCHANGEL HOOK START"
HOOK_END_MARKER = "# ARCHANGEL HOOK END"

HOOK_CONTENT = f"""
{HOOK_START_MARKER}
echo "Running ARCHANGEL review..."
archangel review || true
echo "ARCHANGEL review completed."
{HOOK_END_MARKER}
"""

def install_git_hook():
    repo_root = get_repo_root()
    if not repo_root:
        return False, "Not a git repository."

    hooks_dir = Path(repo_root) / ".git" / "hooks"
    if not hooks_dir.exists():
        return False, f"Git hooks directory not found at {hooks_dir}"

    pre_commit_path = hooks_dir / "pre-commit"

    existing_content = ""
    if pre_commit_path.exists():
        with open(pre_commit_path, "r") as f:
            existing_content = f.read()

    if HOOK_START_MARKER in existing_content:
        # Already installed, maybe update? For now just skip
        return True, "ARCHANGEL hook is already installed."

    # Append or create
    new_content = existing_content
    if not new_content:
        new_content = "#!/bin/sh\n"

    if not new_content.endswith("\n"):
        new_content += "\n"

    new_content += HOOK_CONTENT

    with open(pre_commit_path, "w") as f:
        f.write(new_content)

    # Make it executable
    st = os.stat(pre_commit_path)
    os.chmod(pre_commit_path, st.st_mode | stat.S_IEXEC)

    return True, "Hook installed successfully."

def remove_git_hook():
    repo_root = get_repo_root()
    if not repo_root:
        return False, "Not a git repository."

    pre_commit_path = Path(repo_root) / ".git" / "hooks" / "pre-commit"

    if not pre_commit_path.exists():
        return False, "No pre-commit hook found."

    with open(pre_commit_path, "r") as f:
        content = f.read()

    if HOOK_START_MARKER not in content:
        return False, "ARCHANGEL hook not found in pre-commit file."

    # Remove the block
    start_idx = content.find(HOOK_START_MARKER)
    end_idx = content.find(HOOK_END_MARKER) + len(HOOK_END_MARKER)

    new_content = content[:start_idx] + content[end_idx:]
    new_content = new_content.strip()

    if new_content == "#!/bin/sh" or not new_content:
        # If it's just the shebang or empty, delete the file?
        # Better just leave it empty if there was more before, or delete if it was just ours.
        # For safety, we just write the cleaned content.
        pass

    with open(pre_commit_path, "w") as f:
        f.write(new_content)

    return True, "Hook removed successfully."
