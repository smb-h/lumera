from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel

from shore.extract import build_graph, facts_csv
from shore.graph import Graph

app = FastAPI(title="Lumera shore")
STORE = Path(__file__).with_name("graph.json")
GRAPH = {"value": None}


class ExtractIn(BaseModel):
    data_dir: str


def current():
    if GRAPH["value"] is None and STORE.exists():
        GRAPH["value"] = Graph.load(STORE)
    if GRAPH["value"] is None:
        raise HTTPException(status_code=400, detail="call POST /extract first")
    return GRAPH["value"]


@app.post("/extract")
def extract(body: ExtractIn):
    folder = Path(body.data_dir)
    if not folder.is_dir():
        raise HTTPException(status_code=404, detail="data directory not found")
    graph = build_graph(folder)
    graph.save(STORE)
    GRAPH["value"] = graph
    return {"facts": len(graph.facts()), "nodes": len(graph.nodes), "edges": len(graph.edges)}


@app.get("/facts")
def facts():
    return current().facts()


@app.get("/graph")
def graph():
    return current().to_dict()


@app.get("/facts.csv", response_class=PlainTextResponse)
def facts_csv_route():
    return facts_csv(current())
