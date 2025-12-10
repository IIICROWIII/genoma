import sys
from pathlib import Path

# Add project root to sys.path so "import app" works in tests
ROOT_DIR = Path(__file__).resolve().parent.parent
root_str = str(ROOT_DIR)

if root_str not in sys.path:
    sys.path.insert(0, root_str)
