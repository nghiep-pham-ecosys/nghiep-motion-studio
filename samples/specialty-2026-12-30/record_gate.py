#!/usr/bin/env python3
"""Four checks on a record that an LLM extracted. Offline: the text and the replies are made up, no API is called."""
import json
import re

TEXT = ("Sample A-3 was dried at 393 K for 12 h. Nitrogen uptake was then measured at 77 K. "
        "The BET surface area is 1250 m2/g.")
FIELDS = {"sample": str, "temperature_K": (int, float), "area_m2_g": (int, float), "evidence": str}
LIMITS = {"temperature_K": (0, 2000), "area_m2_g": (0, 10000)}      # exclusive; my choice for this example


def reply(stop="end_turn", cut=None, **changes):
    """A mocked API reply. `changes` replaces fields of the correct record; `cut` keeps only the first characters."""
    record = {"sample": "A-3", "temperature_K": 77, "area_m2_g": 1250, "evidence": "measured at 77 K"} | changes
    return {"stop_reason": stop, "text": json.dumps({k: v for k, v in record.items() if v is not None})[:cut]}


def shape_errors(record):
    """What a schema can say: every field is there, nothing extra, the types fit."""
    if set(record) != set(FIELDS):
        return f"fields differ: {sorted(set(record) ^ set(FIELDS))}"
    wrong = [k for k, t in FIELDS.items() if not isinstance(record[k], t)]
    return f"wrong type: {wrong}" if wrong else None


def gate(r, text):
    """(True, record) or (False, the first check that said no)."""
    if r["stop_reason"] != "end_turn":
        return False, f"1 ending: {r['stop_reason']}"
    record = json.loads(r["text"])
    if problem := shape_errors(record):
        return False, f"2 shape: {problem}"
    for key, (low, high) in LIMITS.items():
        if not low < record[key] < high:
            return False, f"3 value: {key} = {record[key]}"
    quote = record["evidence"]
    if quote not in text:
        return False, "4 source: the quote is not in the text"
    if str(record["temperature_K"]) not in re.findall(r"-?\d+(?:\.\d+)?", quote):
        return False, "4 source: the number is not in the quote"
    return True, record


CASES = [
    ("cut off", reply(stop="max_tokens", cut=40)),
    ("a missing field", reply(area_m2_g=None)),
    ("-77 kelvin", reply(temperature_K=-77)),
    ("a made-up 298", reply(temperature_K=298, evidence="measured at 298 K")),
    ("the correct record", reply()),
    ("the drying step", reply(temperature_K=393, evidence="dried at 393 K for 12 h")),
]

if __name__ == "__main__":
    bad = json.loads(CASES[2][1]["text"])
    print(json.dumps(bad, indent=1))
    print("valid JSON: yes   shape errors:", shape_errors(bad))
    print()
    for name, r in CASES:
        ok, detail = gate(r, TEXT)
        print(f"{name:20}{'ACCEPT  T = ' + str(detail['temperature_K']) + ' K' if ok else 'REJECT  ' + detail}")
