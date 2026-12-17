import sqlite3
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path

DB = Path(__file__).with_name("lumera.sqlite")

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


@contextmanager
def connect(path=DB):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute(
        """
        create table if not exists log (
            id integer primary key,
            at text not null,
            actor text not null,
            action text not null,
            target text not null,
            detail text not null
        )
        """
    )
    db.execute(
        """
        create table if not exists manual (
            id integer primary key,
            fact text, value text, unit text,
            period_start text, period_end text, status text,
            source_place text, stated_by text, stated_on text
        )
        """
    )
    db.execute(
        """
        create table if not exists override (
            key text primary key,
            value text,
            status text,
            deleted integer not null default 0
        )
        """
    )
    db.commit()
    try:
        yield db
        db.commit()
    finally:
        db.close()


def add_log(actor, action, target, detail, path=DB):
    with connect(path) as db:
        cursor = db.execute(
            "insert into log (at, actor, action, target, detail) values (?, ?, ?, ?, ?)",
            (datetime.now().isoformat(timespec="seconds"), actor.strip(), action, target, detail),
        )
        return dict(db.execute("select * from log where id = ?", (cursor.lastrowid,)).fetchone())


def logs(path=DB):
    with connect(path) as db:
        return [dict(row) for row in db.execute("select * from log order by id desc")]


def add_manual(row, path=DB):
    today = date.today().isoformat()
    with connect(path) as db:
        cursor = db.execute(
            """
            insert into manual (fact, value, unit, period_start, period_end, status, source_place, stated_by, stated_on)
            values (?, ?, ?, ?, ?, ?, '', ?, ?)
            """,
            (
                row["fact"],
                row["value"],
                row.get("unit") or "",
                row.get("period_start") or today,
                row.get("period_end") or today,
                row.get("status") or "read",
                row.get("stated_by") or "",
                row.get("stated_on") or today,
            ),
        )
        manual_id = cursor.lastrowid
        db.execute("update manual set source_place = ? where id = ?", (f"row {manual_id}", manual_id))
    return manual_id


def set_override(key, value=None, status=None, deleted=0, path=DB):
    with connect(path) as db:
        db.execute(
            """
            insert into override (key, value, status, deleted) values (?, ?, ?, ?)
            on conflict(key) do update set
                value = excluded.value,
                status = excluded.status,
                deleted = excluded.deleted
            """,
            (key, value, status, int(deleted)),
        )


def _public(row):
    return {column: row.get(column, "") or "" for column in COLUMNS}


def apply(facts, path=DB):
    with connect(path) as db:
        overrides = {row["key"]: dict(row) for row in db.execute("select * from override")}
        manual = [dict(row) for row in db.execute("select * from manual order by id")]
    visible = []
    for row in facts:
        item = _public(row)
        key = f"{item['source_file']}|{item['source_place']}|{item['fact']}"
        change = overrides.get(key)
        if change and change["deleted"]:
            continue
        if change:
            if change["value"] is not None:
                item["value"] = change["value"]
            if change["status"] is not None:
                item["status"] = change["status"]
        item["key"] = key
        visible.append(item)
    for row in manual:
        item = {
            "fact": row["fact"],
            "value": row["value"],
            "unit": row["unit"],
            "period_start": row["period_start"],
            "period_end": row["period_end"],
            "status": row["status"],
            "source_file": "manual",
            "source_place": row["source_place"],
            "stated_by": row["stated_by"],
            "stated_on": row["stated_on"],
            "key": f"manual|{row['source_place']}|{row['fact']}",
        }
        change = overrides.get(item["key"])
        if change and change["deleted"]:
            continue
        if change:
            if change["value"] is not None:
                item["value"] = change["value"]
            if change["status"] is not None:
                item["status"] = change["status"]
        visible.append(item)
    return visible


def graph_events(path=DB):
    nodes = []
    edges = []
    for row in logs(path):
        event_id = f"event:{row['id']}"
        person_id = f"person:{row['actor']}"
        nodes.append({"id": event_id, "type": "event", **row})
        nodes.append({"id": person_id, "type": "person", "name": row["actor"]})
        edges.append({"source": event_id, "target": person_id, "type": "STATED_BY"})
    return nodes, edges
