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
REQUIRED_TABLE = KNOWLEDGE / "migrations" / "required-field-priority.md"
QUARANTINE_NAME = "_quarantine"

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
TRACKING = {
    "evidence_status", "confidence", "consensus",
    "last_verified", "review_due", "version",
}
PROVENANCE_KEYS = {
    "citation", "locator", "quote", "paraphrase", "evidence_ref",
    "label_basis",  # changeset AJ：源文无专名时标注 label 为编者概括
}
LABEL_ALT_KEYS = {"value", "script", "kind"}
# changeset RD：通用正式关系容器（权威输入 KU frontmatter.relations）
# 字段契约见 .agents/skills/01-intake/ingest/references/relation-types.md 二、字段
RELATION_TOP = {"relations"}
RELATION_KEYS = {
    "relation_type", "inverse_relation_type", "target", "target_type",
    "note", "evidence_ref", "claim_id", "confidence",
    "relation_source", "review_status",
}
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


def contract_top_fields(text: str, heading: str) -> set[str]:
    sec = section(text, heading)
    if sec is None:
        return set()
    top = sec.split("####", 1)[0]
    fields: set[str] = set()
    for line in top.splitlines():
        if not line.startswith("|"):
            continue
        cells = split_table_row(line)
        if len(cells) >= 2:
            m = re.match(r"^`([a-z][a-z0-9_]*)`$", cells[1])
            if m:
                fields.add(m.group(1))
    return fields


def contract_container_fields(text: str, heading: str) -> dict[str, set[str]]:
    sec = section(text, heading)
    if sec is None:
        return {}
    containers: dict[str, set[str]] = {}
    current: str | None = None
    for line in sec.splitlines():
        m = re.match(r"^####\s*`([a-z][a-z0-9_]*)\[\]`", line)
        if m:
            current = m.group(1)
            containers.setdefault(current, set())
            continue
        if re.match(r"^####\s+", line):
            current = None
            continue
        if current and line.startswith("|"):
            cells = split_table_row(line)
            if len(cells) >= 2:
                m = re.match(r"^`([a-z][a-z0-9_]*)`$", cells[1])
                if m:
                    containers[current].add(m.group(1))
    return containers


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


COVERAGE = (
    "本校验覆盖：必填键存在性、卡内字段越界、ref 可解析、label ⊆ quote（term 例外，见 changeset AI）、"
    "locator 前缀、summary 长度。"
)
NOT_COVERED = (
    "不覆盖：主体是否位移、范围是否改动、paraphrase 是否引入新事实；专名未校验。"
)

DIR_TO_TYPE = {
    "families": "family", "archives": "archive", "polities": "polity",
    "architectures": "architecture", "persons": "person",
    "institutions": "institution", "places": "place", "works": "work",
    "publications": "publication", "terms": "term",
    "procedures": "procedure", "events": "event",
    "civilizations": "civilization",
}

TYPE_REQUIRED = {
    "family": [],
    "archive": ["custodian_ref", "custody_kind"],
    "polity": ["authority_bearer_refs", "legitimation"],
    "architecture": ["site_ref", "function_primary", "condition", "construction_phases"],
    "person": [],
    "institution": ["institution_kind"],
    "place": ["place_kind"],
    "work": ["work_kind"],
    "publication": ["work_ref", "medium"],
    "term": ["definition", "term_kind"],
    "procedure": ["procedure_kind"],
    "event": ["event_kind", "occurred_at"],
    "civilization": [],
}

# (container, required leaf fields, container required?)
CONTAINERS = {
    "family": [
        ("members", ["person_ref", "role", "lineage_status", "evidence_ref"], False),
        ("alliances", ["counterpart_ref", "union_kind", "person_refs", "direction", "evidence_ref"], False),
        ("custody", ["object_ref", "object_kind", "custody_kind", "holder_ref", "evidence_ref"], False),
        ("records", ["entry_ref", "medium", "evidence_ref"], False),
    ],
    "archive": [
        ("holdings", ["item_ref", "item_kind", "condition"], False),
        ("entries", ["entry_title", "medium", "evidence_ref"], False),
    ],
    "polity": [
        ("procedure", ["kind", "actor_refs", "note", "evidence_ref"], False),
    ],
    "architecture": [
        ("construction_phases", ["period", "change_kind", "evidence_ref"], True),
        ("function_history", ["period", "function", "evidence_ref"], False),
    ],
    "person": [
        ("affiliations", ["org_ref", "role", "evidence_ref"], False),
    ],
    "institution": [
        ("offices", ["office_name", "evidence_ref"], False),
    ],
    "procedure": [
        ("steps", ["seq", "action", "evidence_ref"], False),
    ],
    "event": [
        ("participants", ["actor_ref", "role"], False),
    ],
}


def is_missing(value) -> bool:
    if value is None or value == "":
        return True
    if isinstance(value, (list, dict)) and not value:
        return True
    return False


def line_of(text: str, key: str) -> int | None:
    for i, line in enumerate(text.splitlines(), 1):
        if re.match(rf"^\s*{re.escape(key)}\s*:", line):
            return i
    return None


def entry_lines(text: str, container: str) -> list[int]:
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if re.match(rf"^\s*{re.escape(container)}\s*:", line):
            start = i
            break
    if start is None:
        return []
    entries: list[int] = []
    for j in range(start + 1, len(lines)):
        line = lines[j]
        if re.match(r"^\s*-\s+", line):
            entries.append(j + 1)
        elif re.match(r"^[A-Za-z_][A-Za-z0-9_]*\s*:", line):
            break
    return entries


def required_issues(doc: dict, type_name: str, text: str, rel: str) -> list[str]:
    issues: list[str] = []

    def add(field: str, line: int | None, note: str = "") -> None:
        where = f"{rel}:{line}" if line else f"{rel}:<key absent>"
        issues.append(f"required {where}: {field} missing{note}")

    for key in ("unit_id", "label", "provenance", "version", "evidence_status"):
        if is_missing(doc.get(key)):
            add(key, line_of(text, key))

    provenance = doc.get("provenance")
    if not isinstance(provenance, list) or not provenance:
        add("provenance[]", line_of(text, "provenance"))
    else:
        for i, item in enumerate(provenance):
            if not isinstance(item, dict):
                add(f"provenance[{i}]", line_of(text, "provenance"), " (not a mapping)")
                continue
            if is_missing(item.get("citation")):
                add(f"provenance[{i}].citation", line_of(text, "citation"))
            if is_missing(item.get("quote")) and is_missing(item.get("paraphrase")):
                add(f"provenance[{i}].quote|paraphrase", line_of(text, "quote"))

    for key in TYPE_REQUIRED.get(type_name, []):
        if is_missing(doc.get(key)):
            add(key, line_of(text, key))

    for container, fields, container_required in CONTAINERS.get(type_name, []):
        value = doc.get(container)
        if is_missing(value):
            if container_required:
                add(container, line_of(text, container))
            continue
        if not isinstance(value, list):
            add(container, line_of(text, container), " (not a list)")
            continue
        entries = entry_lines(text, container)
        for i, entry in enumerate(value):
            if not isinstance(entry, dict):
                add(f"{container}[{i}]", entries[i] if i < len(entries) else line_of(text, container), " (not a mapping)")
                continue
            for field in fields:
                if is_missing(entry.get(field)):
                    note = ""
                    if container == "participants" and field == "evidence_ref":
                        note = " [B1b 已裁 · 待字段清单更新后消失]"
                    add(
                        f"{container}[{i}].{field}",
                        entries[i] if i < len(entries) else line_of(text, container),
                        note,
                    )
    return issues


def label_issues(doc: dict, text: str, rel: str,
                 unit_type: str | None = None) -> tuple[list[str], list[str]]:
    failures: list[str] = []
    warnings: list[str] = []
    label = doc.get("label")
    if not isinstance(label, str) or not label:
        return failures, warnings
    quotes = [
        item.get("quote")
        for item in (doc.get("provenance") or [])
        if isinstance(item, dict) and isinstance(item.get("quote"), str)
    ]
    line = line_of(text, "label") or "<key absent>"
    if any(label in quote for quote in quotes):
        return failures, warnings

    basis = [
        item.get("label_basis")
        for item in (doc.get("provenance") or [])
        if isinstance(item, dict)
    ]
    if any(isinstance(b, str) and b.strip() == "编者概括" for b in basis):
        body = " ".join(str(doc.get(k) or "") for k in ("summary", "definition"))
        if "源文未给专名" not in body:
            failures.append(
                f"label {rel}:{line}: label_basis=编者概括 但正文未注明「源文未给专名」"
            )
            return failures, warnings
        warnings.append(
            f"label {rel}:{line}: 编者概括名（源文无专名，changeset AJ）; 专名未校验"
        )
        return failures, warnings

    if unit_type == "term":
        warnings.append(
            f"label {rel}:{line}: not quote substring; term 允许规范化术语（changeset AI）; 专名未校验"
        )
        return failures, warnings

    numbers = re.findall(r"\d+", label)
    corpus = "\n".join(quotes)
    missing = [number for number in numbers if number not in corpus]
    if not numbers:
        failures.append(
            f"label {rel}:{line}: not quote substring; no numeric token; 专名未校验"
        )
    elif missing:
        failures.append(
            f"label {rel}:{line}: not quote substring; numeric tokens missing={missing}; 专名未校验"
        )
    else:
        warnings.append(
            f"label {rel}:{line}: not quote substring; numeric tokens present={numbers}; 专名未校验"
        )
    return failures, warnings


def ref_issues(doc: dict, text: str, rel: str, unit_ids: set[str]) -> tuple[list[str], list[str]]:
    failures: list[str] = []
    warnings: list[str] = []

    def walk(obj, in_relations: bool = False) -> None:
        if isinstance(obj, dict):
            for key, value in obj.items():
                # changeset RD：relations[] 内的 evidence_ref/claim_id 是
                # source-or-claim reference（源文定位或 claim 登记号），不是 KU unit_id；
                # 只校验非空，不参与 unit_ids 解析。其余字段边界照常校验。
                if key == "relations" and isinstance(value, list):
                    for item in value:
                        walk(item, True)
                    continue
                if key.endswith("_ref") or key.endswith("_refs"):
                    values = value if isinstance(value, list) else [value]
                    for target in values:
                        if not isinstance(target, str):
                            continue
                        if target.startswith("unresolved:"):
                            if key == "work_ref":
                                failures.append(
                                    f"ref {rel}:{line_of(text, key) or '<key absent>'}: "
                                    "work_ref unresolved forbidden (G1 work_ref exception)"
                                )
                            continue
                        if in_relations and key in {"evidence_ref", "evidence_refs"}:
                            if not target.strip():
                                failures.append(
                                    f"ref {rel}:{line_of(text, key) or '<key absent>'}: "
                                    "relations evidence_ref is empty"
                                )
                            continue
                        if target not in unit_ids:
                            failures.append(
                                f"ref {rel}:{line_of(text, key) or '<key absent>'}: {key} -> {target} not found"
                            )
                walk(value, in_relations)
        elif isinstance(obj, list):
            for item in obj:
                walk(item, in_relations)

    walk(doc)
    return failures, warnings


def locator_issues(doc: dict, text: str, rel: str) -> tuple[list[str], list[str]]:
    failures: list[str] = []
    warnings: list[str] = []
    for item in doc.get("provenance") or []:
        if not isinstance(item, dict):
            continue
        locator = item.get("locator")
        if locator is None:
            continue
        locator = str(locator)
        line = line_of(text, "locator")
        if not re.match(r"^行\s*\d+", locator):
            failures.append(f"locator {rel}:{line or '<key absent>'}: must start with 行 N, got {locator!r}")
        elif re.match(r"^行\s*\d+\s*[（(]", locator):
            warnings.append(f"locator {rel}:{line or '<key absent>'}: bracketed suffix is warn-only, got {locator!r}")
    return failures, warnings


def summary_issues(doc: dict, text: str, rel: str) -> tuple[list[str], list[str]]:
    failures: list[str] = []
    warnings: list[str] = []
    summary = doc.get("summary")
    if not isinstance(summary, str) or not summary:
        return failures, warnings
    line = line_of(text, "summary")
    body = re.sub(r"\s*依据：\s*行\s*\d+\s*$", "", summary)
    if len(body) > 300:
        failures.append(f"summary {rel}:{line or '<key absent>'}: length {len(body)} > 300 (依据 suffix excluded)")
    tail = summary.rstrip("。.!！?？ ")
    if not re.search(r"依据：\s*行\s*\d+\s*$", tail):
        warnings.append(f"summary {rel}:{line or '<key absent>'}: missing trailing 依据：行 N")
    return failures, warnings


def card_field_issues(doc: dict, contract: str, type_name: str, rel: str) -> list[str]:
    issues: list[str] = []
    heading = CONTRACT_HEADINGS.get(type_name)
    if heading is None:
        return issues
    containers = contract_container_fields(contract, heading)
    top_allowed = ENVELOPE | TRACKING | RELATION_TOP | contract_top_fields(contract, heading) | set(containers)
    extra_top = sorted(set(doc) - top_allowed)
    if extra_top:
        issues.append(f"field-boundary {rel}: extra top-level field(s) {extra_top}")


    for container, allowed in containers.items():
        value = doc.get(container)
        if not isinstance(value, list):
            continue
        for index, item in enumerate(value):
            if not isinstance(item, dict):
                continue
            extra = sorted(set(item) - allowed)
            if extra:
                issues.append(
                    f"field-boundary {rel}: extra field(s) {extra} in {container}[{index}]"
                )

    for index, item in enumerate(doc.get("label_alt") or []):
        if isinstance(item, dict):
            extra = sorted(set(item) - LABEL_ALT_KEYS)
            if extra:
                issues.append(
                    f"field-boundary {rel}: extra field(s) {extra} in label_alt[{index}]"
                )

    for index, item in enumerate(doc.get("provenance") or []):
        if isinstance(item, dict):
            extra = sorted(set(item) - PROVENANCE_KEYS)
            if extra:
                issues.append(
                    f"field-boundary {rel}: extra field(s) {extra} in provenance[{index}]"
                )

    # changeset RD：正式关系条目字段边界（只校验字段名，语义/方向/inverse 由 Agent 与
    # relation-governance.md 裁决，脚本不选择关系语义）
    for index, item in enumerate(doc.get("relations") or []):
        if isinstance(item, dict):
            extra = sorted(set(item) - RELATION_KEYS)
            if extra:
                issues.append(
                    f"field-boundary {rel}: extra field(s) {extra} in relations[{index}]"
                )
    return issues


def required_mirror_issues(text: str) -> list[str]:
    """Compare validator requiredness with required-field-priority.md."""
    issues: list[str] = []
    top: dict[str, set[str]] = {}
    containers: dict[str, dict[str, dict]] = {}

    for line in text.splitlines():
        m = re.match(r"^\|\s*`([^`]+)`[^|]*\|\s*([^|]+?)\s*\|", line)
        if not m:
            continue
        path = m.group(1).strip()
        status = m.group(2).strip()
        type_name = path.split(".", 1)[0]
        if type_name not in TYPES:
            continue
        rest = path[len(type_name) + 1:]

        container = None
        if rest.endswith("[]（容器）"):
            container = rest[:-len("[]（容器）")]
        elif rest.endswith("[]") and "（容器）" in line:
            container = rest[:-2]
        if container:
            containers.setdefault(type_name, {})[container] = {
                "required": status.startswith("缺失"),
                "fields": set(),
            }
            continue

        m_entry = re.match(r"^([a-z_]+)\[\]\.([a-z_]+)$", rest)
        if m_entry:
            container, field = m_entry.groups()
            item = containers.setdefault(type_name, {}).setdefault(
                container, {"required": False, "fields": set()}
            )
            if status.startswith("缺失"):
                item["fields"].add(field)
            continue

        if "." not in rest and status.startswith("缺失"):
            top.setdefault(type_name, set()).add(rest)

    for type_name in TYPES:
        actual_top = set(TYPE_REQUIRED.get(type_name, [])) - {
            container for container, _, _ in CONTAINERS.get(type_name, [])
        }
        expected_top = top.get(type_name, set())
        if actual_top != expected_top:
            issues.append(
                f"requiredness mirror {type_name} top mismatch: "
                f"validator={sorted(actual_top)} table={sorted(expected_top)}"
            )

        actual_containers = {
            container: (required, set(fields))
            for container, fields, required in CONTAINERS.get(type_name, [])
        }
        expected_containers = containers.get(type_name, {})
        for container in sorted(set(actual_containers) | set(expected_containers)):
            actual = actual_containers.get(container)
            expected = expected_containers.get(container)
            if actual is None:
                issues.append(
                    f"requiredness mirror {type_name}.{container}: table has it, validator lacks it"
                )
            elif expected is None:
                issues.append(
                    f"requiredness mirror {type_name}.{container}: validator has it, table lacks it"
                )
            elif actual[0] != expected["required"] or actual[1] != expected["fields"]:
                issues.append(
                    f"requiredness mirror {type_name}.{container}: "
                    f"validator=(required={actual[0]}, fields={sorted(actual[1])}) "
                    f"table=(required={expected['required']}, fields={sorted(expected['fields'])})"
                )
    return issues


def main() -> int:
    template = TEMPLATE.read_text(encoding="utf-8")
    contract = CONTRACT.read_text(encoding="utf-8")
    field_list = FIELD_LIST.read_text(encoding="utf-8")
    failures: list[str] = []
    mirror_issues = required_mirror_issues(REQUIRED_TABLE.read_text(encoding="utf-8"))
    failures.extend(mirror_issues)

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

    # Unregistered card directories must FAIL, not be silently skipped.
    declared_dirs = ", ".join(sorted(DIR_TO_TYPE))
    unregistered: dict[str, list[str]] = {}
    for path in sorted(KNOWLEDGE.glob("*/*.yaml")):
        if path.parent.name == QUARANTINE_NAME or path.parent.name in DIR_TO_TYPE:
            continue
        rel = str(path.relative_to(ROOT)).replace("\\", "/")
        unregistered.setdefault(path.parent.name, []).append(rel)
    for directory, paths in sorted(unregistered.items()):
        failures.append(
            f"unregistered card directory: {directory} "
            f"({len(paths)} yaml; declared: [{declared_dirs}])"
        )

    # Explicit quarantine rule: _quarantine is outside the scan and ref universe.
    # This is not a pending whitelist; the directory is named and skipped.
    card_files = sorted(
        p for p in KNOWLEDGE.glob("*/*.yaml")
        if p.parent.name != QUARANTINE_NAME and p.parent.name in DIR_TO_TYPE
    )
    card_records: list[tuple[Path, dict, str]] = []
    unit_ids: set[str] = set()
    for path in card_files:
        text = path.read_text(encoding="utf-8")
        try:
            data = yaml.safe_load(text)
        except Exception as exc:
            failures.append(f"YAML parse {path}: {exc}")
            continue
        if not isinstance(data, dict):
            failures.append(f"YAML root not mapping: {path}")
            continue
        if "unit_id" not in data:
            failures.append(f"YAML missing unit_id: {path}")
        else:
            unit_ids.add(str(data["unit_id"]))
        card_records.append((path, data, text))

    required_failures: list[str] = []
    label_failures: list[str] = []
    ref_failures: list[str] = []
    locator_failures: list[str] = []
    summary_failures: list[str] = []
    field_boundary_failures: list[str] = []
    warnings: list[str] = []

    for path, data, text in card_records:
        type_name = DIR_TO_TYPE.get(path.parent.name)
        if type_name is None:
            continue
        rel = str(path.relative_to(ROOT)).replace("\\", "/")
        required_failures.extend(required_issues(data, type_name, text, rel))
        lf_label, lw_label = label_issues(data, text, rel, type_name)
        label_failures.extend(lf_label)
        warnings.extend(lw_label)
        rf, rw = ref_issues(data, text, rel, unit_ids)
        ref_failures.extend(rf)
        warnings.extend(rw)
        lf, lw = locator_issues(data, text, rel)
        locator_failures.extend(lf)
        warnings.extend(lw)
        sf, sw = summary_issues(data, text, rel)
        summary_failures.extend(sf)
        warnings.extend(sw)
        field_boundary_failures.extend(card_field_issues(data, contract, type_name, rel))

    failures.extend(required_failures)
    failures.extend(label_failures)
    failures.extend(ref_failures)
    failures.extend(locator_failures)
    failures.extend(summary_failures)
    failures.extend(field_boundary_failures)

    print(COVERAGE)
    print(NOT_COVERED)
    if not mirror_issues:
        print("PASS: requiredness self-check (TYPE_REQUIRED/CONTAINERS ↔ required-field-priority.md)")

    if failures:
        print("FAIL")
        for item in failures:
            print(" -", item)
        print(
            "FAIL counts: "
            f"required={len(required_failures)}, label={len(label_failures)}, "
            f"ref={len(ref_failures)}, locator={len(locator_failures)}, "
            f"summary={len(summary_failures)}, "
            f"field_boundary={len(field_boundary_failures)}"
        )
        if warnings:
            print("WARN")
            for item in warnings:
                print(" -", item)
        print("exit 1 only on FAIL; warn does not affect exit code")
        return 1

    print("PASS: body-template V1-V5")
    print(f"PASS: nullable field existence ({nullable_ok}/{len(NULLABLE_FIELDS)})")
    print("PASS: field list vs template (12 types)")
    print(f"PASS: card field boundary ({len(card_files)} cards)")
    print(f"PASS: card YAML parse ({len(card_files)} files)")
    if warnings:
        print("WARN")
        for item in warnings:
            print(" -", item)
    print("exit 1 only on FAIL; warn does not affect exit code")
    return 0


if __name__ == "__main__":
    sys.exit(main())
