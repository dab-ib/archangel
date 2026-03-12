import os

def load_architecture_rules():
    """
    Reads .architecture.md if it exists in the project root.
    """
    filename = ".architecture.md"
    if os.path.exists(filename):
        with open(filename, "r") as f:
            return f.read()
    return ""
