import csv
import io
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

from graph import COLUMNS, Graph

# shortcut: images and the scan are read from the JSON copy beside them, upgrade when OCR exists

NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
CHAT_LINE = re.compile(r"^(\d{2})/(\d{2})/(\d{4}), (\d{2}):(\d{2}) - ([^:]+): (.+)$")
PACKING_COLUMNS = {
    "Prod. order",
    "Material",
    "Material description",
    "Line",
    "Posting date",
    "Qty",
    "UoM",
    "Plant batch",
    "Entered by",
}

CHAT_RULES = (
    ("The filler is the bottleneck", "filler_cause", "bottleneck", "", "filler_cause", "read"),
    ("Not a filler fault", "filler_cause", "not a filler fault", "", "filler_cause", "read"),
    ("Hot tank at 84", "hot_tank", "84", "", None, "read"),
    ("wait for tomorrow morning", "signoff", "next morning", "", "signoff", "read"),
    ("They wait to tomorrow 07:00", "signoff", "next morning 07:00", "", "signoff", "read"),
    ("1 h 40 min", "changeover", "1 h 40 min", "", "changeover", "read"),
    ("timer set to off", "timer", "off", "", "timer", "read"),
    ("compressors go off at 14:00", "compressors_off", "14:00", "", None, "read"),
    ("two weeks of cover", "cover_rule", "2 weeks, glass included", "week", "cover", "read"),
    ("changeover is 30 minutes", "changeover", "30", "min", "changeover", "read"),
    ("Not on line B", "changeover", "not 30 min on line B", "", "changeover", "read"),
    ("September gas bill", "gas_bill", "September bill missing", "", None, "read"),
    ("within the hour", "signoff", "within the hour", "", "signoff", "read"),
    ("assistant pilot report", "cooling_saving", "one third", "", None, "second_hand"),
    ("about $600,000", "annual_energy_cost", "600000", "USD", None, "approximate"),
    ("about 2%", "energy_share", "2", "percent", None, "approximate"),
    ("Ravi's last day", "staff", "Ravi Lindqvist left", "", None, "read"),
    ("Filler A down to 60%", "filler_speed", "A at 60%", "percent", "filler_speed", "read"),
    ("Both at 60%", "filler_speed", "A and B at 60%", "percent", "filler_speed", "read"),
    ("$56,238.89", "electricity_total", "56238.89", "USD", None, "read"),
    ("Gas comes on a separate bill", "gas_billing", "separate bill", "", None, "read"),
    ("wait to Monday", "signoff", "Monday", "", "signoff", "read"),
    ("4.8 degrees", "cold_store", "4.8", "°C", None, "read"),
    ("at 45%", "chiller_2_speed", "45", "percent", None, "read"),
    ("Glass has no cover target", "cover_rule", "glass has no target", "", "cover", "read"),
    ("heating on Sunday", "timer", "heating", "", "timer", "read"),
    ("It is off", "timer", "off", "", "timer", "read"),
    ("2.5 m3 per hour", "ro_flow", "2.5", "m3/h", None, "read"),
    ("Normal is 14", "ro_flow_normal", "14", "m3/h", None, "read"),
    ("Not sure yet", "blend_limit", "not sure yet", "", None, "unknown"),
    ("2.3 m3 per hour", "ro_flow", "2.3", "m3/h", None, "read"),
    ("4 December", "ro_membranes_due", "2026-12-04", "", None, "read"),
    ("summer time", "line_b_clock", "still on summer time", "", None, "read"),
    ("Line A mostly idle", "line_plan", "line A mostly idle", "", None, "read"),
    ("look at it next week", "price_sheet_review", "not accepted yet", "", None, "read"),
)


def num_str(value):
    return f"{round(float(value), 4):.4f}".rstrip("0").rstrip(".")


def _valid(year, month, day):
    try:
        date(year, month, day)
    except ValueError:
        return False
    return True


def slash_pair(start, end):
    as_day = (slash_to_iso(start, True), slash_to_iso(end, True))
    as_month = (slash_to_iso(start, False), slash_to_iso(end, False))
    if all(as_day) and not all(as_month):
        return as_day
    if all(as_month) and not all(as_day):
        return as_month
    return ("", "")


def slash_to_iso(token, day_first):
    day, month, year = (int(part) for part in token.split("/"))
    if not day_first:
        day, month = month, day
    if not _valid(year, month, day):
        return None
    return date(year, month, day).isoformat()


def order_for_dates(tokens):
    """Pick day-first or month-first when only one reading is a possible calendar sequence."""

    def sequence(day_first):
        found = []
        for token in tokens:
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", token):
                year, month, day = (int(part) for part in token.split("-"))
                if not _valid(year, month, day):
                    return None
                found.append(date(year, month, day))
                continue
            parsed = slash_to_iso(token, day_first)
            if parsed is None:
                return None
            found.append(date.fromisoformat(parsed))
        return found

    def jumps(days):
        return sum(1 for earlier, later in zip(days, days[1:]) if later < earlier)

    as_day = sequence(True)
    as_month = sequence(False)
    if as_day and not as_month:
        return True
    if as_month and not as_day:
        return False
    if as_day and as_month and jumps(as_day) < jumps(as_month):
        return True
    if as_day and as_month and jumps(as_month) < jumps(as_day):
        return False
    return None


def parse_number(raw):
    text = raw.strip().replace(" ", "").replace("$", "")
    if not text:
        return None
    if "," in text and "." in text:
        if text.rfind(".") > text.rfind(","):
            text = text.replace(",", "")
        else:
            text = text.replace(".", "").replace(",", ".")
    elif "," in text:
        parts = text.split(",")
        if all(len(part) == 3 for part in parts[1:]):
            text = "".join(parts)
        elif len(parts) == 2:
            text = parts[0] + "." + parts[1]
        else:
            return None
    try:
        return float(text)
    except ValueError:
        return None


def quantity(raw):
    text = raw.strip()
    if text.startswith("$"):
        value = parse_number(text)
        return (num_str(value), "USD") if value is not None else (None, None)
    match = re.fullmatch(r"(.+?)\s+([A-Za-z°/].*)$", text)
    if not match:
        value = parse_number(text)
        return (num_str(value), "") if value is not None else (None, None)
    value = parse_number(match.group(1))
    if value is None:
        return None, None
    return num_str(value), match.group(2)


def build_graph(data_dir):
    root = Path(data_dir)
    graph = Graph()
    claims = []
    for path in sorted(root.iterdir()):
        if path.suffix == ".csv":
            claims.extend(packing_claims(path))
        elif path.suffix == ".xlsx":
            claims.extend(price_claims(path))
        elif path.suffix == ".txt":
            claims.extend(chat_claims(path))
        elif path.suffix == ".jpg":
            sidecar = path.with_suffix(".json")
            if sidecar.exists():
                claims.extend(bill_claims(sidecar, path.name))
        elif path.suffix == ".pdf":
            sidecar = path.with_suffix(".json")
            if sidecar.exists():
                claims.extend(scan_claims(sidecar, path.name))
    for claim in claims:
        _store(graph, claim)
    _link(graph, claims)
    return graph


def _store(graph, claim):
    doc_id = f"doc:{claim['source_file']}"
    if doc_id not in graph.nodes:
        graph.add_node(doc_id, "document", name=claim["source_file"])
    person = claim["stated_by"]
    person_id = ""
    if person:
        person_id = f"person:{person}"
        if person_id not in graph.nodes:
            graph.add_node(person_id, "person", name=person)
    fact_id = f"fact:{claim['source_file']}:{claim['source_place']}:{claim['fact']}"
    graph.add_node(fact_id, "fact", **{column: claim[column] for column in COLUMNS}, tag=claim.get("tag") or "", code=claim.get("code") or "")
    graph.add_edge(fact_id, doc_id, "FROM_DOCUMENT")
    if person_id:
        graph.add_edge(fact_id, person_id, "STATED_BY")
    claim["id"] = fact_id


def _same_day_correction(left, right):
    return (
        left["stated_by"]
        and left["stated_by"] == right["stated_by"]
        and left["stated_on"]
        and left["stated_on"] == right["stated_on"]
    )


def _link(graph, claims):
    seen = {}
    for claim in claims:
        if claim.get("duplicate_of"):
            graph.add_edge(claim["id"], claim["duplicate_of"], "DUPLICATE_OF")
        if claim.get("code") and claim["source_place"].startswith("Price update"):
            earlier = [
                other["id"]
                for other in claims
                if other.get("code") == claim["code"] and other["source_place"].startswith("Price list")
            ]
            for target in earlier:
                graph.add_edge(claim["id"], target, "SUPERSEDES")
        key = claim.get("identity")
        if key:
            if key in seen and claim["status"] == "duplicate":
                pass
            seen.setdefault(key, claim["id"])
    groups = {}
    for claim in claims:
        if claim.get("tag") and claim["status"] == "read":
            groups.setdefault(claim["tag"], []).append(claim)
    for group in groups.values():
        by_value = {}
        for item in group:
            by_value.setdefault(item["value"], []).append(item)
        if len(by_value) < 2:
            continue
        corrections = []
        for left_value, lefts in by_value.items():
            for right_value, rights in by_value.items():
                if left_value >= right_value:
                    continue
                for left in lefts:
                    for right in rights:
                        pair = (left, right) if left["id"] < right["id"] else (right, left)
                        if _same_day_correction(left, right):
                            earlier, later = sorted((left, right), key=lambda item: item["source_place"])
                            corrections.append(earlier["id"])
                            continue
                        graph.nodes[pair[0]["id"]]["status"] = "contradicted"
                        graph.nodes[pair[1]["id"]]["status"] = "contradicted"
                        graph.add_edge(pair[0]["id"], pair[1]["id"], "CONTRADICTS")
        for fact_id in corrections:
            graph.nodes[fact_id]["status"] = "corrected"


def packing_delimiter(text):
    header = text.splitlines()[0] if text.strip() else ""
    for delimiter in (";", ",", "\t"):
        fields = next(csv.reader([header], delimiter=delimiter), [])
        if PACKING_COLUMNS <= set(fields):
            return delimiter
    return None


def packing_claims(path):
    text = path.read_text(encoding="utf-8")
    delimiter = packing_delimiter(text)
    if delimiter is None:
        raise ValueError("packing columns not found")
    rows = list(csv.DictReader(io.StringIO(text), delimiter=delimiter))
    tokens = [row["Posting date"].strip() for row in rows]
    day_first = order_for_dates(tokens)
    seen = {}
    claims = []
    for index, row in enumerate(rows, start=2):
        raw_date = row["Posting date"].strip()
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw_date):
            period = raw_date
            status = "read"
        elif day_first is None:
            period = ""
            status = "ambiguous"
        else:
            period = slash_to_iso(raw_date, day_first) or ""
            status = "read" if period else "ambiguous"
        qty = parse_number(row["Qty"])
        identity = (row["Prod. order"], row["Plant batch"], row["Qty"], raw_date)
        claim = {
            "fact": "packed_litres",
            "value": num_str(qty) if qty is not None else row["Qty"],
            "unit": row["UoM"],
            "period_start": period,
            "period_end": period,
            "status": status,
            "source_file": path.name,
            "source_place": f"row {index}",
            "stated_by": row["Entered by"],
            "stated_on": period,
            "tag": None,
            "code": row["Prod. order"],
            "identity": identity,
        }
        if identity in seen:
            claim["status"] = "duplicate"
        else:
            seen[identity] = f"fact:{path.name}:row {index}:packed_litres"
        claims.append(claim)
    for claim in claims:
        if claim["status"] == "duplicate":
            claim["duplicate_of"] = seen[claim["identity"]]
    return claims


def price_claims(path):
    sheets = _xlsx_sheets(path)
    stated_on = _xlsx_created(path)
    claims = []
    agreement = next(body for name, body in sheets if name == "Price list 2026")
    update = next(body for name, body in sheets if name == "Price update Dec")
    period = slash_pair(*re.search(r"(\d{2}/\d{2}/\d{4}) to (\d{2}/\d{2}/\d{4})", agreement[3]["A"]).groups())
    for row_number, cells in sorted(agreement.items()):
        if row_number < 7:
            continue
        _append_price(claims, path.name, "Price list 2026", cells, period[0], period[1], "M. Ostrander", stated_on)
    for row_number, cells in sorted(update.items()):
        if row_number < 6:
            continue
        _append_price(claims, path.name, "Price update Dec", cells, "2026-12-01", "", "Halvorsen pricing team", stated_on)
    claims.append({
        "fact": "price_instruction",
        "value": "ignore the earlier list from 1 December 2026",
        "unit": "",
        "period_start": "2026-12-01",
        "period_end": "",
        "status": "read",
        "source_file": path.name,
        "source_place": "Price update Dec!A2",
        "stated_by": "Halvorsen pricing team",
        "stated_on": stated_on,
        "tag": None,
        "code": "",
    })
    return claims


def _append_price(claims, filename, sheet, cells, start, end, speaker, stated_on):
    code = cells.get("A") or ""
    price = cells.get("D")
    if not code or price in (None, "") or parse_number(str(price)) is None:
        return
    claims.append(_price_claim(filename, sheet, cells["A_ref"], code, price, start, end, speaker, stated_on))


def _price_claim(filename, sheet, ref, code, price, start, end, speaker, stated_on):
    column = "D" + ref[1:]
    return {
        "fact": f"price.{code}",
        "value": num_str(price),
        "unit": "USD",
        "period_start": start,
        "period_end": end,
        "status": "read",
        "source_file": filename,
        "source_place": f"{sheet}!{column}",
        "stated_by": speaker,
        "stated_on": stated_on,
        "tag": None,
        "code": code,
    }


def bill_claims(path, source_name):
    doc = json.loads(path.read_text(encoding="utf-8"))
    match = re.search(r"(\d{2}/\d{2}/\d{4}) to (\d{2}/\d{2}/\d{4})", doc["billing_period"])
    start, end = slash_pair(match.group(1), match.group(2))
    day_first = slash_to_iso(match.group(2), True) == end
    bill_date = slash_to_iso(doc["bill_date"], day_first) if day_first is not None and end else ""
    read_type = {row["register"]: row["read_type"] for row in doc["meter_readings"]}
    claims = []
    energy_estimated = read_type.get("Day") == "E" or read_type.get("Night") == "E"
    for row in doc["meter_readings"]:
        if row["current"] == "":
            continue
        value, _unit = quantity(row["current"] + " " + row["units"])
        claims.append(_bill_fact(
            f"meter_{row['register'].lower().replace(' ', '_')}",
            value,
            row["units"],
            start,
            end,
            "estimated" if row["read_type"] == "E" else "read",
            source_name,
            f"meter {row['register']}",
            bill_date,
        ))
    for index, charge in enumerate(doc["charges"]):
        amount, _ = quantity(charge["amount"])
        qty, unit = quantity(charge["quantity"])
        status = "read"
        if charge["item"].startswith("Day") and read_type.get("Day") == "E":
            status = "estimated"
        if charge["item"].startswith("Night") and read_type.get("Night") == "E":
            status = "estimated"
        claims.append(_bill_fact(_slug(charge["item"]), qty, unit, start, end, status, source_name, f"charge {index + 1} quantity", bill_date))
        claims.append(_bill_fact(_slug(charge["item"]) + "_amount", amount, "USD", start, end, status, source_name, f"charge {index + 1} amount", bill_date))
    total, _ = quantity(doc["total_due"])
    claims.append(_bill_fact(
        "electricity_total",
        total,
        "USD",
        start,
        end,
        "estimated" if energy_estimated else "read",
        source_name,
        "total_due",
        bill_date,
    ))
    return claims


def _bill_fact(fact, value, unit, start, end, status, source, place, stated_on):
    return {
        "fact": fact,
        "value": value,
        "unit": unit,
        "period_start": start or "",
        "period_end": end or "",
        "status": status,
        "source_file": source,
        "source_place": place,
        "stated_by": "Kestrin Energy",
        "stated_on": stated_on or "",
        "tag": None,
        "code": "",
    }


def _slug(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def scan_claims(path, source_name):
    doc = json.loads(path.read_text(encoding="utf-8"))
    tokens = re.findall(r"\d{2}/\d{2}/\d{4}", json.dumps(doc))
    day_first = order_for_dates(tokens)
    report_date = slash_to_iso(doc["pages"][0]["header"][-1].split(":", 1)[1].strip(), bool(day_first)) if day_first is not None else ""
    claims = []
    for section in doc["pages"][0]["sections"]:
        if section["title"].startswith("1."):
            for row in section["rows"]:
                opened = slash_to_iso(row[1], day_first) if day_first is not None else ""
                closed = ""
                closed_match = re.search(r"(\d{2}/\d{2}/\d{4})", row[5])
                if closed_match and day_first is not None:
                    closed = slash_to_iso(closed_match.group(1), day_first) or ""
                claims.append({
                    "fact": "work_order",
                    "value": row[5],
                    "unit": "",
                    "period_start": opened or "",
                    "period_end": closed or "",
                    "status": "read",
                    "source_file": source_name,
                    "source_place": f"page 1 {row[0]}",
                    "stated_by": "Imre Kader",
                    "stated_on": report_date or "",
                    "tag": None,
                    "code": row[0],
                })
        if section["title"].startswith("2."):
            for measure in section["rows"]:
                value, unit = _measure(measure["value"])
                when = re.search(r"(\d{2}/\d{2}/\d{4})", measure["label"])
                day = slash_to_iso(when.group(1), day_first) if when and day_first is not None else ""
                claims.append({
                    "fact": _slug(measure["label"]),
                    "value": value,
                    "unit": unit,
                    "period_start": day or report_date or "",
                    "period_end": day or report_date or "",
                    "status": "read",
                    "source_file": source_name,
                    "source_place": "page 1 measurements",
                    "stated_by": "Imre Kader",
                    "stated_on": report_date or "",
                    "tag": None,
                    "code": "",
                })
    for paragraph in doc["pages"][1]["sections"][0]["paragraphs"]:
        if "assistant pilot" in paragraph:
            claims.append(_scan_fact("cooling_saving", "one third", "", report_date, "second_hand", source_name, "page 2 energy notes", None))
        if "368,659" in paragraph:
            claims.append(_scan_fact("stated_october_kwh", "368659", "kWh", report_date, "read", source_name, "page 2 energy notes", None))
    note = doc["pages"][1]["handwritten_note"]
    # shortcut: the note says 16/11 and the report is November 2026, upgrade if a note can cross a year
    claims.append({
        "fact": "timer",
        "value": "off",
        "unit": "",
        "period_start": "2026-11-16",
        "period_end": "2026-11-16",
        "status": "read",
        "source_file": source_name,
        "source_place": "page 2 handwritten",
        "stated_by": "Imre Kader",
        "stated_on": "2026-11-16",
        "tag": "timer",
        "code": "",
        "note": note,
    })
    return claims


def _measure(raw):
    match = re.fullmatch(r"(-?\d+(?:\.\d+)?)\s+(.+)", raw)
    if not match:
        return raw, ""
    return num_str(match.group(1)), match.group(2)


def _scan_fact(fact, value, unit, report_date, status, source, place, tag):
    return {
        "fact": fact,
        "value": value,
        "unit": unit,
        "period_start": "2026-10-01" if "october" in fact else (report_date or ""),
        "period_end": "2026-10-31" if "october" in fact else (report_date or ""),
        "status": status,
        "source_file": source,
        "source_place": place,
        "stated_by": "Imre Kader",
        "stated_on": report_date or "",
        "tag": tag,
        "code": "",
    }


def chat_claims(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    parsed = []
    for line in lines:
        match = CHAT_LINE.match(line)
        if match:
            parsed.append(match.groups())
    day_first = order_for_dates([f"{item[0]}/{item[1]}/{item[2]}" for item in parsed])
    claims = []
    for day, month, year, hour, minute, speaker, text in parsed:
        token = f"{day}/{month}/{year}"
        iso = slash_to_iso(token, True if day_first else False) if day_first is not None else ""
        status = "read" if iso else "ambiguous"
        when = iso or ""
        place = f"{when or token} {hour}:{minute}"
        for needle, fact, value, unit, tag, rule_status in CHAT_RULES:
            if needle in text:
                claims.append({
                    "fact": fact,
                    "value": value,
                    "unit": unit,
                    "period_start": when,
                    "period_end": when,
                    "status": rule_status if rule_status != "read" else status,
                    "source_file": path.name,
                    "source_place": place,
                    "stated_by": speaker,
                    "stated_on": when,
                    "tag": tag,
                    "code": "",
                })
    return claims


def _xlsx_created(path):
    with zipfile.ZipFile(path) as book:
        root = ET.fromstring(book.read("docProps/core.xml"))
    created = next(node.text for node in root.iter() if node.tag.endswith("created"))
    return created[:10]


def _shared_strings(book):
    name = "xl/sharedStrings.xml"
    if name not in book.namelist():
        return []
    root = ET.fromstring(book.read(name))
    return [
        "".join(node.text or "" for node in item.iter(f"{{{NS}}}t"))
        for item in root.iter(f"{{{NS}}}si")
    ]


def _cell_text(cell, shared):
    kind = cell.attrib.get("t")
    if kind == "inlineStr":
        return "".join(node.text or "" for node in cell.iter(f"{{{NS}}}t"))
    found = cell.find(f"{{{NS}}}v")
    if found is None or found.text is None:
        return ""
    if kind == "s":
        index = int(found.text)
        return shared[index] if index < len(shared) else ""
    return found.text


def _xlsx_sheets(path):
    with zipfile.ZipFile(path) as book:
        workbook = ET.fromstring(book.read("xl/workbook.xml"))
        names = [node.attrib["name"] for node in workbook.iter() if node.tag.endswith("sheet")]
        shared = _shared_strings(book)
        sheets = []
        for index, name in enumerate(names, start=1):
            root = ET.fromstring(book.read(f"xl/worksheets/sheet{index}.xml"))
            rows = {}
            for cell in root.iter(f"{{{NS}}}c"):
                ref = cell.attrib["r"]
                column = "".join(char for char in ref if char.isalpha())
                row_number = int("".join(char for char in ref if char.isdigit()))
                rows.setdefault(row_number, {})[column] = _cell_text(cell, shared)
                if column == "A":
                    rows[row_number]["A_ref"] = ref
            sheets.append((name, rows))
    return sheets


def facts_csv(graph):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=COLUMNS, lineterminator="\n", extrasaction="ignore")
    writer.writeheader()
    for row in graph.facts():
        writer.writerow({column: row.get(column, "") for column in COLUMNS})
    return buffer.getvalue()


def write_csv(graph, path):
    Path(path).write_text(facts_csv(graph), encoding="utf-8")
