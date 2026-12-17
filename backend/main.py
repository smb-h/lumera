import base64
import sys
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "work"))

from chat import current_lines, reply, suggested_lines  # noqa: E402
from shore.extract import build_graph  # noqa: E402
from store import add_log, add_manual, apply, graph_events, logs, set_override  # noqa: E402

DATA = ROOT / "data"
INBOX = Path(__file__).with_name("inbox")


class AskIn(BaseModel):
    question: str
    actor: str
    page: str = "records"


class FactIn(BaseModel):
    actor: str
    fact: str
    value: str
    unit: str = ""
    status: str = "read"
    stated_by: str = ""


class ChangeIn(BaseModel):
    actor: str
    key: str
    value: str | None = None
    status: str | None = None
    deleted: bool = False


class UploadIn(BaseModel):
    actor: str
    name: str
    content_base64: str


def facts():
    return apply(app.state.graph.facts())


def require_actor(actor):
    if not actor.strip():
        raise HTTPException(status_code=400, detail="say who you are")


@asynccontextmanager
async def lifespan(app):
    app.state.graph = build_graph(DATA)
    yield


app = FastAPI(title="Lumera", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/facts")
def facts_route():
    return facts()


@app.get("/log")
def log_route():
    return logs()


@app.get("/plan")
def plan_route():
    rows = facts()
    return {"current": current_lines(rows), "suggested": suggested_lines(rows)}


@app.get("/graph")
def graph_route():
    payload = app.state.graph.to_dict()
    nodes, edges = graph_events()
    payload["nodes"].extend(nodes)
    payload["edges"].extend(edges)
    return payload


@app.post("/ask")
def ask_route(body: AskIn):
    require_actor(body.actor)
    result = reply(body.question, facts())
    add_log(body.actor, "asked", body.page, body.question)
    return result


@app.post("/facts")
def create_fact(body: FactIn):
    require_actor(body.actor)
    if not body.fact.strip() or not body.value.strip():
        raise HTTPException(status_code=400, detail="fact and value are required")
    add_manual(body.model_dump())
    add_log(body.actor, "added", body.fact, body.value)
    return facts()


@app.post("/facts/change")
def change_fact(body: ChangeIn):
    require_actor(body.actor)
    set_override(body.key, body.value, body.status, int(body.deleted))
    add_log(body.actor, "deleted" if body.deleted else "changed", body.key, body.value or body.status or "")
    return facts()


@app.post("/upload")
def upload(body: UploadIn):
    require_actor(body.actor)
    name = Path(body.name).name
    if not name:
        raise HTTPException(status_code=400, detail="name the file")
    INBOX.mkdir(exist_ok=True)
    target = INBOX / name
    target.write_bytes(base64.b64decode(body.content_base64))
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / name
        copy.write_bytes(target.read_bytes())
        found = build_graph(folder).facts()
    for row in found:
        add_manual({**row, "stated_by": row.get("stated_by") or body.actor})
    add_log(body.actor, "uploaded", name, f"{len(found)} facts")
    return {"facts": len(found), "rows": facts()}
