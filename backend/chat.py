import json
import urllib.request

from ask import ask

MODEL_URL = "https://text.pollinations.ai/openai"
HINTS = {
    "estimated": "Do not speak this as a measurement. Wait for an actual read.",
    "contradicted": "These claims disagree. Ask the person who stated them which one stands.",
    "unknown": "They said they do not know. Ask again.",
    "approximate": "This was said as about. Ask for the record.",
    "second_hand": "This repeats a document that is not here. Ask for that document.",
    "ambiguous": "The date can be read two ways. Do not guess the day.",
    "corrected": "This line was replaced the same day. Use the later line.",
}


def open_items(facts):
    return [row for row in facts if row.get("status") not in {"read", "duplicate"}]


def current_lines(facts):
    wanted = {"electricity_total", "filler_speed", "cover_rule", "blend_limit", "gas_bill", "price_sheet_review"}
    return [row for row in facts if row.get("fact") in wanted and row.get("status") != "duplicate"]


def suggested_lines(facts):
    lines = []
    for row in open_items(facts):
        hint = HINTS.get(row["status"], "Look at this before using it.")
        lines.append({
            "hint": hint,
            "fact": row["fact"],
            "value": row["value"],
            "status": row["status"],
            "stated_by": row.get("stated_by") or "",
            "source_file": row["source_file"],
        })
    return lines[:12]


def complete(prompt, opener=urllib.request.urlopen):
    body = json.dumps({
        "model": "openai",
        "messages": [
            {"role": "system", "content": "Answer only from the claims you are given. Cite the source file. If they do not answer the question, say you do not know. Do not invent a number."},
            {"role": "user", "content": prompt},
        ],
    }).encode()
    request = urllib.request.Request(MODEL_URL, data=body, headers={"Content-Type": "application/json"})
    with opener(request, timeout=20) as response:
        payload = json.loads(response.read().decode())
    return payload["choices"][0]["message"]["content"].strip()


def reply(question, facts, opener=urllib.request.urlopen):
    grounded = ask(question, facts)
    if not grounded["claims"]:
        return {"answer": "I do not know.", "claims": [], "from": "record"}
    claim_text = "\n".join(
        f"{row['fact']} = {row['value']} {row.get('unit', '')} [{row['status']}] {row['source_file']} {row['source_place']}"
        for row in grounded["claims"]
    )
    prompt = f"Claims:\n{claim_text}\n\nQuestion: {question}"
    try:
        text = complete(prompt, opener)
    except Exception:
        text = grounded["answer"]
        return {"answer": text, "claims": grounded["claims"], "from": "record"}
    return {"answer": text, "claims": grounded["claims"], "from": "model"}
