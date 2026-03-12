import sys
from pathlib import Path

# Ensure the 'archangel' package is in the Python path
sys.path.append(str(Path(__file__).resolve().parent))

from archangel.cli import app

if __name__ == "__main__":
    app()
