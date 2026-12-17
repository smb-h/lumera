import sys
from pathlib import Path

from shore.extract import build_graph, write_csv

data_dir, out = sys.argv[1], sys.argv[2]
graph = build_graph(Path(data_dir))
write_csv(graph, Path(out))
graph.save(Path(__file__).with_name("graph.json"))
print(len(graph.facts()))
