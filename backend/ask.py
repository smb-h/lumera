import re

SPEAK = "read"
SKIP = "duplicate"
MONTHS = {
    "october": "2026-10",
    "oct": "2026-10",
    "november": "2026-11",
    "nov": "2026-11",
    "december": "2026-12",
    "dec": "2026-12",
}
TOPICS = (
    ("electric", ("electricity_total", "day_energy", "night_energy", "demand", "standing", "meter_")),
    ("power", ("electricity_total", "day_energy", "night_energy")),
    ("kwh", ("day_energy", "night_energy", "stated_october_kwh")),
    ("price", ("price.", "price_instruction", "price_sheet")),
    ("cover", ("cover_rule",)),
    ("glass", ("cover_rule",)),
    ("gas", ("gas_bill", "gas_billing")),
    ("filler", ("filler_",)),
    ("changeover", ("changeover",)),
    ("timer", ("timer",)),
    ("membrane", ("ro_", "blend_limit")),
    ("pack", ("packed_litres",)),
)
BILL_WORDS = ("pay", "paid", "cost", "total", "bill")
STOP = {"what", "when", "where", "which", "with", "from", "that", "this", "have", "does", "did", "about", "many", "much"}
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


def _public(row):
    return {column: row.get(column, "") for column in COLUMNS}


def _matches(fact, names):
    return any(fact == name or fact.startswith(name) for name in names)


def ask(question, facts):
    text = " ".join(question.split())
    if not text:
        return {"answer": "Ask a question about the plant.", "claims": []}
    low = text.lower()
    month = next((prefix for name, prefix in MONTHS.items() if re.search(rf"\b{name}\b", low)), None)
    names = []
    for word, topics in TOPICS:
        if re.search(rf"\b{word}", low):
            names.extend(topics)
    if names:
        hits = [row for row in facts if _matches(row["fact"], names)]
    else:
        words = [word for word in re.findall(r"[a-z0-9]+", low) if len(word) > 3 and word not in STOP]
        hits = [
            row for row in facts
            if words and any(word in f"{row['fact']} {row['value']} {row.get('stated_by', '')}".lower() for word in words)
        ]
    if month:
        in_month = [row for row in hits if str(row.get("period_start", "")).startswith(month)]
        if in_month:
            hits = in_month
    if any(word in low for word in BILL_WORDS):
        totals = [row for row in hits if row["fact"] == "electricity_total"]
        if totals:
            hits = totals
        documents = [row for row in hits if str(row.get("source_file", "")).endswith((".jpg", ".pdf"))]
        if documents:
            hits = documents
    hits = [row for row in hits if row.get("status") != SKIP]
    if not hits:
        return {"answer": "I do not know.", "claims": []}
    shown = hits[:8]
    claims = [_public(row) for row in shown]
    if len(hits) > 8:
        return {
            "answer": f"I have {len(hits)} matching rows. Ask for one date or one line.",
            "claims": claims,
        }
    if len(hits) == 1 and hits[0]["status"] == SPEAK:
        row = hits[0]
        unit = f" {row['unit']}" if row.get("unit") else ""
        return {
            "answer": f"{row['value']}{unit}, from {row['source_file']}, {row['source_place']}.",
            "claims": claims,
        }
    if len(hits) == 1:
        return {
            "answer": f"I will not speak this as a measurement. It is {hits[0]['status']}.",
            "claims": claims,
        }
    return {"answer": "I cannot give one figure. These claims disagree or are not measurements.", "claims": claims}
