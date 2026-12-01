#!/usr/bin/env python3
"""Validate body-template.md against knowledge-unit-field-contract.md (V1-V5)."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / ".agents/skills/01-intake/ingest/references/body-template.md"
CONTRACT = ROOT / ".agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md"

TYPES = [
    "family", "archive", "polity", "architecture", "person", "institution",
    "place", "work", "publication", "term", "procedure", "event",
]

CONTRACT_HEADINGS = {
    "family": "### 6.1 family",
    "archive": "### 6.2 archive",
    "polity": "### 6.3 polity",
    "architecture": "### 6.4 architecture",
    "person": "### 6.5 person",
    "institution": "### 6.6 institution",
    "place": "### 6.7 place",
    "work": "### 6.9 work",
    "publication": "### 6.10 publication",
    "term": "### 6.11 term",
    "procedure": "### 6.12 procedure",
    "event": "### 6.13 event",
}

ENVELOPE = {"unit_id", "label", "label_alt", "provenance"}
NON_FIELDS = {
    "ref", "refs", "string", "text", "map", "int", "number", "date",
    "enum", "array", "bool", "null", "from", "to", "unresolved",
}


def section(text: str, heading: str) -> str | None:
    start = text.find(heading)
    if start < 0:
        return None
    rest = text[start + len(heading):]
    match = re.search(r"^#{2,3} ", rest, re.M)
    end = start + len(heading) + (match.start() if match else len(rest))
    return text[start:end]


def contract_fields(text: str, heading: str) -> set[str] | None:
    sec = section(text, heading)
    if sec is None:
        return None
    fields: set[str] = set()
    in_deleted = False
    for line in sec.splitlines():
        if "已删除的字段" in line:
            in_deleted = True
            continue
        if re.match(r"^#{2,4} ", line):
            in_deleted = False
        if in_deleted:
            continue
        # container headings, e.g. "#### `members[]` — 成员"
        m = re.match(r"^####\s*`([a-z][a-z0-9_]*)\[\]`", line)
        if m:
            fields.add(m.group(1))
        # table first-column leaf fields
        m = re.match(r"^\|\s*`([a-z][a-z0-9_]*)`\s*\|", line)
        if m:
            fields.add(m.group(1))
    return fields


def template_fields(text: str, type_name: str) -> set[str] | None:
    sec = section(text, f"### {type_name}")
    if sec is None:
        return None
    fields: set[str] = set()
    for line in sec.splitlines():
        m = re.match(r"^([a-z][a-z0-9_]*):", line)
        if m:
            fields.add(m.group(1))
        for m in re.finditer(r"([a-z][a-z0-9_]*)\s*\(", line):
            fields.add(m.group(1))
    return fields - ENVELOPE - NON_FIELDS


def main() -> int:
    template = TEMPLATE.read_text(encoding="utf-8")
    contract = CONTRACT.read_text(encoding="utf-8")
    failures: list[str] = []

    # V1: bidirectional field-set equality per type
    for typ in TYPES:
        cf = contract_fields(contract, CONTRACT_HEADINGS[typ])
        tf = template_fields(template, typ)
        if cf is None:
            failures.append(f"V1 {typ}: contract section not found")
            continue
        if tf is None:
            failures.append(f"V1 {typ}: template section not found")
            continue
        missing = sorted(cf - tf)
        extra = sorted(tf - cf)
        if missing or extra:
            failures.append(f"V1 {typ}: missing_in_template={missing} extra_in_template={extra}")

    type_text = "\n".join(section(template, f"### {typ}") or "" for typ in TYPES)

    # V2: no prefilled null / [] / "" values
    for line in type_text.splitlines():
        if re.match(r"^[a-z][a-z0-9_]*:\s*(null|\[\]|\"\")\s*(#.*)?$", line):
            failures.append(f"V2 prefilled value: {line.strip()}")

    # V3: no non-comment values on field lines
    for line in type_text.splitlines():
        m = re.match(r"^[a-z][a-z0-9_]*:\s*([^#\s].*)$", line)
        if m:
            failures.append(f"V3 non-comment value: {line.strip()}")

    # V4: no retired field names used as field keys
    prohibited = {
        "title", "name_en", "name_zh", "sources", "scope",
        "legitimation_note", "type", "status", "rule_note",
    }
    for line in type_text.splitlines():
        m = re.match(r"^([a-z][a-z0-9_]*):", line)
        if m and m.group(1) in prohibited:
            failures.append(f"V4 prohibited field: {m.group(1)}")

    # V5: no civilization skeleton section
    if re.search(r"^###\s+civilization\b", template, re.M):
        failures.append("V5 civilization skeleton section found")

    if failures:
        print("FAIL")
        for item in failures:
            print(" -", item)
        return 1

    print("PASS: body-template V1-V5")
    return 0


if __name__ == "__main__":
    sys.exit(main())
