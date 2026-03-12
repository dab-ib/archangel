import os
import stat
from pathlib import Path
from archangel.git_utils import get_repo_root, get_hooks_dir

HOOK_START_MARKER = "# ARCHANGEL HOOK START"
HOOK_END_MARKER = "# ARCHANGEL HOOK END"

HOOKS_CONFIG = {
    "pre-commit": f"""
{HOOK_START_MARKER}
echo "Running ARCHANGEL review..."
# Ensure output is visible during git commit by using /dev/tty if available
if [ -c /dev/tty ]; then
  archangel review > /dev/tty 2>&1
else
  archangel review
fi
echo "ARCHANGEL review completed."
{HOOK_END_MARKER}
""",
    "commit-msg": f"""
{HOOK_START_MARKER}
echo "Validating commit message with ARCHANGEL..."
# Read the current commit message
COMMIT_MSG_FILE=$1
COMMIT_MSG=$(cat "$COMMIT_MSG_FILE")

# Ensure output is visible during git commit by using /dev/tty if available
if [ -c /dev/tty ]; then
  archangel validate-commit-msg "$COMMIT_MSG_FILE" > /dev/tty 2>&1
  STATUS=$?
else
  archangel validate-commit-msg "$COMMIT_MSG_FILE"
  STATUS=$?
fi

if [ $STATUS -ne 0 ]; then
  echo "ARCHANGEL detected issues with the commit message format."
  echo "Suggesting an improved version..."
  if [ -c /dev/tty ]; then
    archangel commit-msg --message "$COMMIT_MSG" --update-file "$COMMIT_MSG_FILE" < /dev/tty > /dev/tty
  else
    archangel commit-msg --message "$COMMIT_MSG" --update-file "$COMMIT_MSG_FILE"
  fi
fi

# We don't block the commit even if validation failed or suggestion was declined
exit 0
{HOOK_END_MARKER}
""",
}

def install_git_hook():
    hooks_dir_path = get_hooks_dir()
    if not hooks_dir_path:
        return False, "Not a git repository or hooks directory not found."

    hooks_dir = Path(hooks_dir_path)
    if not hooks_dir.exists():
        try:
            hooks_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            return False, f"Could not create hooks directory at {hooks_dir}: {e}"

    results = []
    for hook_name, hook_content in HOOKS_CONFIG.items():
        hook_path = hooks_dir / hook_name
        
        existing_content = ""
        if hook_path.exists():
            with open(hook_path, "r") as f:
                existing_content = f.read()

        if HOOK_START_MARKER in existing_content:
            results.append(f"{hook_name} already has ARCHANGEL hook.")
            continue

        # Append or create
        new_content = existing_content
        if not new_content:
            new_content = "#!/bin/sh\n"
        
        if not new_content.endswith("\n"):
            new_content += "\n"
        
        new_content += hook_content

        with open(hook_path, "w") as f:
            f.write(new_content)

        # Make it executable
        try:
            st = os.stat(hook_path)
            os.chmod(hook_path, st.st_mode | stat.S_IEXEC)
        except Exception as e:
            results.append(f"Warning: Could not set executable permissions for {hook_name}: {e}")

    return True, f"Hooks updated in {hooks_dir_path}"

def remove_git_hook():
    hooks_dir_path = get_hooks_dir()
    if not hooks_dir_path:
        return False, "Not a git repository."

    hooks_dir = Path(hooks_dir_path)
    if not hooks_dir.exists():
        return True, "Hooks directory does not exist, nothing to remove."

    removed_hooks = []
    for hook_name in HOOKS_CONFIG.keys():
        hook_path = hooks_dir / hook_name
        if not hook_path.exists():
            continue

        with open(hook_path, "r") as f:
            content = f.read()

        if HOOK_START_MARKER not in content:
            continue

        # Remove the block
        start_idx = content.find(HOOK_START_MARKER)
        end_idx = content.find(HOOK_END_MARKER) + len(HOOK_END_MARKER)

        # Try to capture a newline after the end marker if it exists
        if end_idx < len(content) and content[end_idx] == '\n':
            end_idx += 1

        new_content = content[:start_idx] + content[end_idx:]
        
        # Check if the file is just a shebang or effectively empty
        clean_content = new_content.strip()
        if clean_content == "#!/bin/sh" or not clean_content:
            # Patterns often suggest keeping it if it had other things, 
            # but if it's just ours we could delete it.
            # The requirement says "choose the simpler and safer implementation".
            # Writing back the cleaned content (possibly just shebang) is safer.
            with open(hook_path, "w") as f:
                f.write(new_content)
        else:
            with open(hook_path, "w") as f:
                f.write(new_content)
        
        removed_hooks.append(hook_name)

    if not removed_hooks:
        return True, "No ARCHANGEL hooks found to remove."

    return True, f"Removed ARCHANGEL section from: {', '.join(removed_hooks)}"
