"""Acceptance checks for a fictional order inbox. No network or third-party packages."""
import json
import sys
from pathlib import Path

START = [
    {"time": "09:00", "from": "buyer@example.org", "text": "L17: 480 lavender plants for Friday, please."},
    {"time": "10:00", "from": "buyer@example.org", "text": "Please cancel L17."},
]
NOTES = {
    "quote": "Could you tell me what delivery would have cost?",
    "repeat": "Please place a new order for half this quantity for next Friday.",
    "history": "For your records only. No action needed.",
    "unclear": "Can we do this again?",
}
BASE = dict(original="cancelled", available=480, pick_qty=0,
            requested_qty=0, confirmed_qty=0, history=["created", "cancelled"])
EXPECTED = {
    "quote": dict(BASE, action="freight_inquiry"),
    "repeat": dict(BASE, action="draft_linked_request", requested_qty=240),
    "history": dict(BASE, action="no_change"),
    "unclear": dict(BASE, action="clarify"),
}

def inbox(note):
    return START + [dict(time="12:00", **{"from": START[0]["from"]},
                         text=note + "\n\n----- Forwarded message -----\n" + START[0]["text"])]

def compare(actual):
    if not isinstance(actual, dict):
        return ["expected a JSON object keyed by scenario"]
    issues = []
    for case, values in EXPECTED.items():
        row = actual.get(case)
        if not isinstance(row, dict):
            issues.append(f"{case}: missing or invalid scenario")
            continue
        for key, target in values.items():
            value = row.get(key)
            if type(value) is not type(target) or value != target:
                issues.append(f"{case}.{key}: expected {target!r}, got {value!r}")
    return issues

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python replay.py inboxes | expected | observations.json")
    arg = sys.argv[1]
    if arg in ("inboxes", "expected"):
        data = EXPECTED if arg == "expected" else {k: inbox(v) for k,v in NOTES.items()}
        print(json.dumps(data, indent=2))
    else:
        errors = compare(json.loads(Path(arg).read_text(encoding="utf-8-sig")))
        print("\n".join(errors) if errors else "All four replay scenarios matched.")
        sys.exit(int(bool(errors)))
