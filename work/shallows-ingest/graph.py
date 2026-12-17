import json
from pathlib import Path


COLUMNS = (
    "fact",
    "value",
    "unit",
    "period_start",
    "period_end",
    "status",
    "source_file",
    "source_place",
    "stated_by",
    "stated_on",
)


class Graph:
    def __init__(self):
        self.nodes = {}
        self.edges = []

    def add_node(self, node_id, node_type, **props):
        self.nodes[node_id] = {"id": node_id, "type": node_type, **props}
        return node_id

    def add_edge(self, source, target, edge_type):
        self.edges.append({"source": source, "target": target, "type": edge_type})

    def facts(self):
        rows = [node for node in self.nodes.values() if node["type"] == "fact"]
        rows.sort(key=lambda row: (row["source_file"], row["source_place"], row["fact"]))
        return rows

    def to_dict(self):
        return {"nodes": list(self.nodes.values()), "edges": self.edges}

    def save(self, path):
        Path(path).write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path):
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        graph = cls()
        for node in raw["nodes"]:
            node = dict(node)
            graph.nodes[node["id"]] = node
        graph.edges = raw["edges"]
        return graph
