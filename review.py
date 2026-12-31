"""Check the handbook POA&M and produce a dated management summary."""
import argparse
import hashlib
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.request import urlopen

import jsonschema
import regex

SOURCE = "https://github.com/usnistgov/OSCAL/releases/download/v1.2.3/oscal_poam_schema.json"
DIGEST = "f4fd94487408a9589954b5b92d88965c984d4f79b85365cc574b860898759437"


def unicode_pattern(validator, expression, value, schema):
    # NIST patterns use Unicode properties absent from Python's built-in re.
    if isinstance(value, str) and not regex.search(expression, value):
        yield jsonschema.ValidationError(f"Value fails pattern {expression}")


def validate(document):
    cache = Path("schema.json")
    if cache.exists():
        raw = cache.read_bytes()
    else:
        with urlopen(SOURCE, timeout=30) as response:
            raw = response.read()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected schema checksum")
    if not cache.exists():
        cache.write_bytes(raw)
    validator = jsonschema.validators.extend(
        jsonschema.Draft7Validator, {"pattern": unicode_pattern}
    )
    validator(json.loads(raw), format_checker=jsonschema.FormatChecker()).validate(document)


def index_by_id(records):
    result = {record["uuid"]: record for record in records}
    if len(result) != len(records):
        raise ValueError("Duplicate record UUID")
    return result


def snapshot_date(plan):
    stamp = datetime.fromisoformat(plan["metadata"]["last-modified"])
    return stamp.astimezone(timezone.utc).date()


def review(plan, as_of):
    """Apply local tracking rules to the one-risk-per-item handbook register."""
    if as_of < snapshot_date(plan):
        raise ValueError("Review date predates this snapshot. Load an earlier revision.")
    risks = index_by_id(plan["risks"])
    observations = index_by_id(plan["observations"])
    tickets = set()
    rows = []
    for item in plan["poam-items"]:
        fields = {p["name"]: p["value"].strip() for p in item["props"]}
        ticket, owner = fields.get("ticket"), fields.get("owner")
        if not owner or not ticket or ticket in tickets:
            raise ValueError("Missing owner or invalid ticket")
        tickets.add(ticket)
        link, = item["related-risks"]
        risk = risks.pop(link["risk-uuid"], None)
        if not risk:
            raise ValueError("Missing or reused risk")
        obs, = risk["related-observations"]
        evidence = observations.get(obs["observation-uuid"], {}).get("relevant-evidence", [])
        if not any(e.get("href", "").strip() for e in evidence):
            raise ValueError("Missing source reference")
        due = datetime.fromisoformat(risk["deadline"]).astimezone(timezone.utc).date()
        if risk["status"] == "closed":
            if not item.get("remarks", "").strip():
                raise ValueError("Closed item needs a verification note")
            state = "Closed"
        elif risk["status"] != "open":
            raise ValueError("Unexpected status for this register")
        elif due < as_of:
            state = "Overdue"
        elif due <= as_of + timedelta(days=7):
            state = "Due within 7 days"
        else:
            state = "Open"
        rows.append((ticket, item["title"], owner, due, state))
    if risks:
        raise ValueError("Risk has no tracking item")
    return sorted(rows, key=lambda row: (row[4] == "Closed", row[3], row[0]))


def report(rows, as_of, plan):
    pending = sum(row[4] != "Closed" for row in rows)
    late = sum(row[4] == "Overdue" for row in rows)
    lines = [f"# Handbook review · {as_of}", "",
             f"{pending} open · {late} overdue · {len(rows) - pending} closed", "",
             "| ID | Action area | Owner | Due (UTC) | Status |",
             "| --- | --- | --- | --- | --- |"]
    for row in rows:
        lines.append("| " + " | ".join(map(str, row)) + " |")
    lines.extend(["", "## Next actions and closure notes", ""])
    items = {p["value"].strip(): item for item in plan["poam-items"]
             for p in item["props"] if p["name"] == "ticket"}
    for ticket, _, _, _, state in rows:
        item = items[ticket]
        note = item["remarks"] if state == "Closed" else item["description"]
        lines.extend([f"**{ticket}** · {note}", ""])
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--as-of", type=date.fromisoformat,
                        help="UTC review date (defaults to the register's last modification date)")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = json.loads(Path("poam.json").read_text(encoding="utf-8"))
    validate(data)
    plan = data["plan-of-action-and-milestones"]
    as_of = args.as_of or snapshot_date(plan)
    try:
        result = report(review(plan, as_of), as_of, plan)
    except ValueError as error:
        parser.error(str(error))
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")
