#!/usr/bin/env python3
"""Validate body-template.md against the field contract and the field usage list.

Checks:
- V1-V5: template <-> contract alignment and template hygiene.
- 2.2: direct existence assertions for the 19 nullable fields.
- 2.3: independent cross-check: template fields vs
  01-domain/step3-field-usage-list.md (same-type field sets).
"""
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / ".agents/skills/01-intake/ingest/references/body-template.md"
CONTRACT = ROOT / ".agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md"
FIELD_LIST = ROOT / "01-domain/step3-field-usage-list.md"
KNOWLEDGE = ROOT / "04-knowledge"

# civilization is excluded by design: fields: undefined in types.yaml, envelope-only
# (contract 6.15), and no body-template skeleton (V5). The 12-type scope is intentional.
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

# Fields with nullable types that a naive "type cell" parser can drop.
NULLABLE_FIELDS = [
    "family.members.generation",
    "family.alliances.terms_note",
    "family.custody.place_ref",
    "family.records.issuer_ref",
    "archive.entries.issuer_ref",
    "polity.succession_rule",
    "polity.seat_ref",
    "architecture.footprint_area",
    "architecture.storey_count",
    "architecture.construction_phases.sponsor_ref",
    "person.origin_place_ref",
    "institution.seat_ref",
    "institution.parent_ref",
    "place.admin_parent_ref",
    "place.coord_lat",
    "place.coord_lng",
    "publication.publisher_ref",
    "term.parent_term_ref",
    "event.place_ref",
]


def section(text: str, heading: str) -> str | None:
    start = text.find(heading)
    if start < 0:
        return None
    rest = text[start + len(heading):]
    match = re.search(r"^#{2,3} ", rest, re.M)
    end = start + len(heading) + (match.start() if match else len(rest))
    return text[start:end]


def split_table_row(line: str) -> list[str]:
    """Split a Markdown table row without breaking on escaped pipes (\\|)."""
    return [cell.strip() for cell in line.replace(r"\|", "\x00").split("|")]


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
        # table first-column leaf fields; safe against escaped pipes
        if line.startswith("|"):
            cells = split_table_row(line)
            if len(cells) >= 2:
                m = re.match(r"^`([a-z][a-z0-9_]*)`$", cells[1])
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


def list_fields(text: str, type_name: str) -> set[str]:
    """Independent parser: field list rows, not the contract parser."""
    fields: set[str] = set()
    pattern = re.compile(rf"^\|\s*`{re.escape(type_name)}\.([^`]+)`\s*\|")
    for line in text.splitlines():
        m = pattern.match(line)
        if m:
            fields.add(m.group(1).split(".")[-1])
    return fields


def main() -> int:
    template = TEMPLATE.read_text(encoding="utf-8")
    contract = CONTRACT.read_text(encoding="utf-8")
    field_list = FIELD_LIST.read_text(encoding="utf-8")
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

    # 2.2: direct existence assertions for nullable fields
    nullable_ok = 0
    for path in NULLABLE_FIELDS:
        typ, rest = path.split(".", 1)
        leaf = rest.split(".")[-1]
        cf = contract_fields(contract, CONTRACT_HEADINGS[typ])
        tf = template_fields(template, typ)
        if cf is None:
            failures.append(f"2.2 {path}: contract section not found")
            continue
        if tf is None:
            failures.append(f"2.2 {path}: template section not found")
            continue
        if leaf not in cf:
            failures.append(f"2.2 {path}: missing in contract")
        if leaf not in tf:
            failures.append(f"2.2 {path}: missing in template")
        if leaf in cf and leaf in tf:
            nullable_ok += 1

    # 2.3: independent cross-check, template fields vs field usage list
    for typ in TYPES:
        tf = template_fields(template, typ)
        lf = list_fields(field_list, typ)
        if tf is None:
            failures.append(f"2.3 {typ}: template section not found")
            continue
        missing_in_list = sorted(tf - lf)
        extra_in_list = sorted(lf - tf)
        if missing_in_list or extra_in_list:
            failures.append(
                f"2.3 {typ}: missing_in_list={missing_in_list} extra_in_list={extra_in_list}"
            )

    # Card YAML parse assertion: every unit file under 04-knowledge/<type>/.
    card_files = sorted(KNOWLEDGE.glob("*/*.yaml"))
    for path in card_files:
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception as exc:
            failures.append(f"YAML parse {path}: {exc}")
            continue
        if not isinstance(data, dict):
            failures.append(f"YAML root not mapping: {path}")
        elif "unit_id" not in data:
            failures.append(f"YAML missing unit_id: {path}")

    if failures:
        print("FAIL")
        for item in failures:
            print(" -", item)
        return 1

    print("PASS: body-template V1-V5")
    print(f"PASS: nullable field existence ({nullable_ok}/{len(NULLABLE_FIELDS)})")
    print("PASS: field list vs template (12 types)")
    print(f"PASS: card YAML parse ({len(card_files)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
