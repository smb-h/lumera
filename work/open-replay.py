import csv
import io
import json
import re
import shutil
import sys
import tempfile
import time
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "shallows-ingest"))

from extract import (  # noqa: E402
    CHAT_LINE,
    _xlsx_created,
    build_graph,
    order_for_dates,
    packing_delimiter,
    slash_to_iso,
)

DATA = ROOT.parent / "data"
LOG = ROOT / "open-replay-log.csv"
ASK = {"estimated", "approximate", "second_hand", "contradicted", "unknown", "ambiguous"}
ASK_FACTS = {"gas_bill", "price_sheet_review"}
# A paid model was not called. Local price assumed for the log.
PRICE_PER_MILLION = 0

COLUMNS = (
    "week_start",
    "week_end",
    "arrived",
    "claims",
    "kept",
    "compacted",
    "forgotten",
    "ask_again",
    "runtime_ms",
    "storage_bytes",
    "full_bytes",
    "tokens",
    "dollars",
)


def monday(day):
    return day - timedelta(days=day.weekday())


def parse_token(token, day_first):
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", token):
        return date.fromisoformat(token)
    if day_first is None:
        return None
    parsed = slash_to_iso(token, day_first)
    return date.fromisoformat(parsed) if parsed else None


def chat_day_first(path):
    tokens = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = CHAT_LINE.match(line)
        if match:
            day, month, year = match.group(1), match.group(2), match.group(3)
            tokens.append(f"{day}/{month}/{year}")
    return order_for_dates(tokens)


def message_day(line, day_first):
    match = re.match(r"^(\d{2})/(\d{2})/(\d{4}), (\d{2}):(\d{2}) - ", line)
    if not match:
        return None
    return parse_token(f"{match.group(1)}/{match.group(2)}/{match.group(3)}", day_first)


def place_of(line, day_first):
    match = CHAT_LINE.match(line)
    if not match:
        return None
    day, month, year, hour, minute = match.group(1), match.group(2), match.group(3), match.group(4), match.group(5)
    token = f"{day}/{month}/{year}"
    iso = slash_to_iso(token, day_first) if day_first is not None else ""
    return f"{iso or token} {hour}:{minute}"


def packing_rows(path):
    text = path.read_text(encoding="utf-8")
    delimiter = packing_delimiter(text)
    rows = list(csv.DictReader(io.StringIO(text), delimiter=delimiter))
    tokens = [row["Posting date"].strip() for row in rows]
    day_first = order_for_dates(tokens)
    dated = []
    for row in rows:
        raw = row["Posting date"].strip()
        dated.append((parse_token(raw, day_first), row))
    return delimiter, rows[0].keys(), dated


def write_packing(dest, delimiter, fieldnames, dated, end):
    kept = [row for when, row in dated if when is None or when <= end]
    if not kept:
        return 0
    with dest.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter=delimiter, lineterminator="\n")
        writer.writeheader()
        writer.writerows(kept)
    return len(kept)


def bill_day(path):
    return parse_token(json.loads(path.read_text(encoding="utf-8"))["bill_date"], True)


def scan_day(path):
    match = re.search(r"(\d{4})(\d{2})(\d{2})", path.name)
    return date(int(match.group(1)), int(match.group(2)), int(match.group(3)))


def compact(graph):
    payload = json.loads(json.dumps(graph.to_dict()))
    for node in payload["nodes"]:
        if node.get("type") == "fact" and node.get("status") == "duplicate":
            for key in list(node):
                if key not in {"id", "type", "fact", "status", "source_file", "source_place"}:
                    del node[key]
    return len(json.dumps(payload, separators=(",", ":")).encode())


def full_size(graph):
    return len(json.dumps(graph.to_dict(), separators=(",", ":")).encode())


def ask_count(facts):
    count = 0
    for row in facts:
        if row["status"] in ASK or row["fact"] in ASK_FACTS:
            count += 1
    return count


def replay():
    chat_path = DATA / "shift-leads-group-chat.txt"
    day_first = chat_day_first(chat_path)
    chat_lines = []
    for line in chat_path.read_text(encoding="utf-8").splitlines():
        when = message_day(line, day_first)
        if when is not None:
            chat_lines.append((when, line))
    delimiter, fieldnames, dated = packing_rows(DATA / "ERP_export_packing_Nov2026.csv")
    bills = []
    for path in sorted(DATA.glob("IMG_*.jpg")):
        bills.append((bill_day(path.with_suffix(".json")), path))
    price_path = next(DATA.glob("*.xlsx"))
    price_on = date.fromisoformat(_xlsx_created(price_path))
    scan_path = next(DATA.glob("*.pdf"))
    scan_on = scan_day(scan_path)
    first = min([when for when, _line in chat_lines] + [when for when, _row in dated if when])
    last = max(
        [when for when, _line in chat_lines]
        + [when for when, _row in dated if when]
        + [when for when, _path in bills]
        + [price_on, scan_on]
    )
    weeks = []
    start = monday(first)
    while start <= last:
        weeks.append((start, start + timedelta(days=6)))
        start += timedelta(days=7)
    log = []
    for week_start, week_end in weeks:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            arrived = []
            fresh = [
                line for when, line in chat_lines
                if week_start <= when <= week_end
            ]
            seen = [line for when, line in chat_lines if when <= week_end]
            if seen:
                (folder / chat_path.name).write_text("\n".join(seen) + "\n", encoding="utf-8")
            if fresh:
                arrived.append(f"chat {len(fresh)}")
            packed = write_packing(folder / "ERP_export_packing_Nov2026.csv", delimiter, fieldnames, dated, week_end)
            new_packed = sum(1 for when, _row in dated if when is not None and week_start <= when <= week_end)
            if new_packed:
                arrived.append(f"packing {new_packed}")
            for when, path in bills:
                if when <= week_end:
                    shutil.copy(path, folder / path.name)
                    shutil.copy(path.with_suffix(".json"), folder / path.with_suffix(".json").name)
                    if week_start <= when <= week_end:
                        arrived.append(path.name)
            if price_on <= week_end:
                shutil.copy(price_path, folder / price_path.name)
                if week_start <= price_on <= week_end:
                    arrived.append(price_path.name)
            if scan_on <= week_end:
                shutil.copy(scan_path, folder / scan_path.name)
                side = scan_path.with_suffix(".json")
                shutil.copy(side, folder / side.name)
                if week_start <= scan_on <= week_end:
                    arrived.append(scan_path.name)
            if packed == 0 and (folder / "ERP_export_packing_Nov2026.csv").exists():
                (folder / "ERP_export_packing_Nov2026.csv").unlink()
            started = time.perf_counter()
            graph = build_graph(folder)
            elapsed_ms = (time.perf_counter() - started) * 1000
            facts = graph.facts()
            places = {row["source_place"] for row in facts if row["source_file"] == chat_path.name}
            slice_first = order_for_dates(
                [f"{match.group(1)}/{match.group(2)}/{match.group(3)}" for line in seen if (match := CHAT_LINE.match(line))]
            )
            forgotten = 0
            for line in fresh:
                place = place_of(line, slice_first)
                if place is None or place not in places:
                    forgotten += 1
            kept = sum(1 for row in facts if row["status"] != "duplicate")
            compacted_n = sum(1 for row in facts if row["status"] == "duplicate")
            log.append({
                "week_start": week_start.isoformat(),
                "week_end": week_end.isoformat(),
                "arrived": ", ".join(arrived),
                "claims": len(facts),
                "kept": kept,
                "compacted": compacted_n,
                "forgotten": forgotten,
                "ask_again": ask_count(facts),
                "runtime_ms": f"{elapsed_ms:.3f}",
                "storage_bytes": compact(graph),
                "full_bytes": full_size(graph),
                "tokens": 0,
                "dollars": 0,
            })
    return log


def main():
    log = replay()
    with LOG.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(log)
    claims = [int(row["claims"]) for row in log]
    assert claims == sorted(claims)
    assert claims[-1] == 211
    assert all(row["tokens"] == 0 and row["dollars"] == 0 for row in log)
    runtime = sum(float(row["runtime_ms"]) for row in log)
    weeks = len(log)
    last = log[-1]
    print(f"weeks {weeks}")
    print(f"runtime_ms {runtime:.3f}")
    print(f"year_runtime_ms {runtime / weeks * 52:.3f}")
    print(f"storage_bytes {last['storage_bytes']}")
    print(f"full_bytes {last['full_bytes']}")
    print(f"year_storage_bytes {int(last['storage_bytes']) / weeks * 52:.1f}")
    print(f"price_per_million {PRICE_PER_MILLION}")
    for row in log:
        print(
            f"{row['week_start']} claims={row['claims']} kept={row['kept']} "
            f"compacted={row['compacted']} forgotten={row['forgotten']} "
            f"ask={row['ask_again']} ms={row['runtime_ms']} bytes={row['storage_bytes']} {row['arrived']}"
        )


if __name__ == "__main__":
    main()
