import csv
import json
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

from extract import (
    CHAT_LINE,
    _link,
    _store,
    _xlsx_sheets,
    bill_claims,
    chat_claims,
    packing_claims,
    packing_delimiter,
    price_claims,
    scan_claims,
)
from graph import COLUMNS, Graph


class Refuse(Exception):
    pass


def file_row(name, value, status, place=""):
    return {
        "fact": "file",
        "value": str(value),
        "unit": "",
        "period_start": "",
        "period_end": "",
        "status": status,
        "source_file": name,
        "source_place": place,
        "stated_by": "",
        "stated_on": "",
    }


def _sibling_image(path):
    for suffix in (".jpg", ".pdf"):
        sibling = path.with_suffix(suffix)
        if sibling.exists():
            return sibling.name
    return ""


def claims_from(path):
    kind = path.suffix.lower()
    if kind == ".csv":
        if packing_delimiter(path.read_text(encoding="utf-8")) is None:
            raise Refuse("packing columns not found")
        return packing_claims(path)
    if kind == ".xlsx":
        names = {name for name, _body in _xlsx_sheets(path)}
        if "Price list 2026" not in names or "Price update Dec" not in names:
            raise Refuse("not a Halvorsen price workbook")
        return price_claims(path)
    if kind == ".txt":
        lines = path.read_text(encoding="utf-8").splitlines()
        if not any(CHAT_LINE.match(line) for line in lines):
            raise Refuse("not a shift-lead chat")
        return chat_claims(path)
    if kind == ".jpg":
        return _bill(path)
    if kind == ".pdf":
        return _scan(path)
    if kind == ".json":
        if _sibling_image(path):
            return []
        raise Refuse("JSON is not a known source")
    raise Refuse(f"unknown file kind {kind or path.name}")


def _reading(path):
    sidecar = path.with_suffix(".json")
    if not sidecar.exists():
        raise Refuse("no text reading beside this file")
    return json.loads(sidecar.read_text(encoding="utf-8"))


def _bill(path):
    doc = _reading(path)
    needed = ("billing_period", "meter_readings", "charges", "total_due", "bill_date")
    if any(key not in doc for key in needed):
        raise Refuse("bill reading is not a known shape")
    return bill_claims(path.with_suffix(".json"), path.name)


def _scan(path):
    doc = _reading(path)
    if "pages" not in doc:
        raise Refuse("report reading is not a known shape")
    return scan_claims(path.with_suffix(".json"), path.name)


def run(folder):
    root = Path(folder)
    claims = []
    reports = []
    for path in sorted(item for item in root.iterdir() if item.is_file()):
        try:
            found = claims_from(path)
        except Refuse as error:
            reports.append((path.name, "refused", str(error)))
            continue
        except (UnicodeDecodeError, json.JSONDecodeError, zipfile.BadZipFile, KeyError, ValueError, StopIteration, ET.ParseError):
            reports.append((path.name, "refused", "not a known shape"))
            continue
        claims.extend(found)
        note = ""
        if path.suffix.lower() == ".json":
            note = f"reading of {_sibling_image(path)}"
        reports.append((path.name, "read", note))
    graph = Graph()
    for claim in claims:
        _store(graph, claim)
    _link(graph, claims)
    facts = [{column: row.get(column, "") for column in COLUMNS} for row in graph.facts()]
    counts = {}
    for row in facts:
        counts[row["source_file"]] = counts.get(row["source_file"], 0) + 1
    files = []
    for name, status, place in reports:
        value = counts.get(name, 0) if status == "read" else 0
        files.append(file_row(name, value, status, place))
    return facts + files


def write_rows(path, rows):
    with Path(path).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main(argv):
    if len(argv) != 3:
        print("usage: python ingest.py INPUT_FOLDER OUTPUT.csv", file=sys.stderr)
        return 2
    folder = Path(argv[1])
    if not folder.is_dir():
        print("input folder not found", file=sys.stderr)
        return 2
    rows = run(folder)
    write_rows(argv[2], rows)
    facts = sum(1 for row in rows if row["fact"] != "file")
    print(facts)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
