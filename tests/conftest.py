import sys
from pathlib import Path

# ensure the project root is on sys.path (tests couldnt find services)
PROJECT_ROOT = Path(__file__).resolve().parents[1]
project_root_str = str(PROJECT_ROOT)
if project_root_str not in sys.path:
    sys.path.insert(0, project_root_str)
