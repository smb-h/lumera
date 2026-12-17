import sys
from pathlib import Path

_folder = Path(__file__).resolve().parents[1] / "shallows-ingest"
if str(_folder) not in sys.path:
    sys.path.insert(0, str(_folder))

from extract import build_graph, facts_csv, write_csv
