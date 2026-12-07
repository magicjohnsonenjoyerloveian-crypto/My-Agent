"""relation 受控执行器（changeset RD，2026-12-06）。

按 .agents/skills/05-quality/lint/references/relation-governance.md「类型化写回」：
    relation candidate
 -> Agent 审查端点、方向、relation_type 与证据范围   [账本里已 approved / evidence_backed_relation]
 -> approved exact apply plan                        [本脚本 render_plan]
 -> dry-run diff                                     [--dry-run]
 -> map-driven relation apply                        [本脚本，常驻执行器]
 -> relation consistency + index rebuild             [全量重建 relation-index.yml]
 -> applied / no_delta / blocked                     [账本写回]

权威输入是 KU frontmatter.relations；04-knowledge/quality/relation-index.yml
只是可重建 R2 投影。脚本只做机械校验与渲染，绝不选择关系语义/方向/强度。

前置契约变更（changeset RD）：validate_body_template.py 放行 relations 顶层字段
+ 字段边界校验；knowledge-unit-field-contract.md 新增「一之二」节。

用法：
  python pipeline/apply_relations.py --dry-run
  python pipeline/apply_relations.py --apply
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[4]
B = ROOT / "06-runtime/automation/wdhi-2026-12-05"
PKG = ROOT / "03-processing/2026-margolin-world-design-history-i"
LEDGER = PKG / "candidate-ledger.jsonl"
MANIFEST = PKG / "manifest.json"
SUMMARY = PKG / "summary.md"
GUARD = ROOT / "scripts/agent_guard.py"
VOCAB = ROOT / ".agents/skills/01-intake/ingest/references/relation-types.yml"
INDEX = ROOT / "04-knowledge/quality/relation-index.yml"
TARGET = "04-knowledge/quality/relation-index.yml"
TODAY = "2026-12-06"

MARKER_BEGIN = "# BEGIN relations (managed by apply_relations.py; changeset RD)"
MARKER_END = "# END relations (managed by apply_relations.py; changeset RD)"
BLOCKED_KM = {"undetermined", "potential_conflict"}

INDEX_NOTICE = (
    "本索引由 apply_relations.py 全量重建，是可重建 R2 投影；"
    "权威关系是 KU frontmatter.relations，不得把本投影当作关系事实源或反向改写知识事实。"
)


def sha(p: Path) -> str:
    return "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest()


def sync_counts(rows: list[dict], manifest: dict) -> dict:
    counts = Counter(r["state"] for r in rows)
    manifest["candidate_counts"].update({
        "total": len(rows),
        **{k: counts.get(k, 0) for k in
           ["pending", "applied", "blocked", "deferred", "duplicate_skipped"]},
    })
    t = SUMMARY.read_text(encoding="utf-8")
    pattern = r"累计\s*\d+\s*候选[:：]\s*pending \d+、duplicate_skipped \d+、deferred \d+、blocked \d+、applied \d+"
    new = (f'累计{len(rows)}候选：pending {counts.get("pending",0)}、duplicate_skipped {counts.get("duplicate_skipped",0)}、'
           f'deferred {counts.get("deferred",0)}、blocked {counts.get("blocked",0)}、applied {counts.get("applied",0)}')
    t, _ = re.subn(pattern, new, t)
    SUMMARY.write_text(t, encoding="utf-8", newline="\n")
    manifest["output_hashes"]["candidate-ledger.jsonl"] = sha(LEDGER)
    manifest["output_hashes"]["summary.md"] = sha(SUMMARY)
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8", newline="\n")
    return manifest["candidate_counts"]


def write_ledger(rows: list[dict]) -> None:
    LEDGER.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
                      encoding="utf-8", newline="\n")


def run_guard(ids: list[str]) -> bool:
    if not ids:
        return True
    lst = B / "guard-ids-REL-tmp.txt"
    lst.write_text("\n".join(ids) + "\n", encoding="utf-8", newline="\n")
    cmd = [sys.executable, str(GUARD), "check", "--action", "apply",
           "--candidate-list", str(lst), "--target", TARGET, "--json"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(ROOT))
    try:
        out = json.loads(r.stdout)
    except Exception:
        print("guard parse failed:", r.stdout[:800], r.stderr[:400])
        return False
    print("guard[%s]: %s (%d ids)" % (TARGET.split("/")[-1],
                                     "ALLOW" if out["allowed"] else "DENY", len(ids)))
    if not out["allowed"]:
        for x in out["reasons"]:
            print("   -", x)
    return out["allowed"]


def gates() -> bool:
    r1 = subprocess.run([sys.executable, "scripts/validate_body_template.py"],
                        capture_output=True, text=True, cwd=str(ROOT))
    fails = [l for l in r1.stdout.splitlines() if l.startswith("FAIL")]
    r2 = subprocess.run([sys.executable, "scripts/validate_processing_package.py",
                         str(PKG.relative_to(ROOT))],
                        capture_output=True, text=True, cwd=str(ROOT))
    res = next((l for l in r2.stdout.splitlines() if l.startswith("RESULT")), "RESULT: ?")
    r3 = subprocess.run([sys.executable, "scripts/build_graph.py"],
                        capture_output=True, text=True, cwd=str(ROOT))
    graph = r3.stdout.splitlines()[0] if r3.stdout else "?"
    print("body FAIL=%d | %s | %s" % (len(fails), res, graph))
    return len(fails) == 0 and res.startswith("RESULT: PASS") and bool(graph)


def load_vocab() -> tuple[set[str], dict]:
    d = yaml.safe_load(VOCAB.read_text(encoding="utf-8"))
    return set(d.get("types", [])), dict(d.get("inverse", {}) or {})


def card_unit_id(path: Path) -> str | None:
    if not path.exists():
        return None
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        return (doc or {}).get("unit_id")
    except Exception:
        return None


def validate(rel: dict, types: set[str], inverse: dict) -> list[str]:
    """机械校验；不选择关系语义、方向、强度或作者责任。"""
    errs: list[str] = []
    cid = rel["candidate_id"]
    p = rel.get("payload", {})
    if rel.get("state") != "pending":
        errs.append(f"{cid}: state={rel.get('state')!r}, expected pending")
    if (rel.get("decision") or {}).get("status") != "approved":
        errs.append(f"{cid}: decision.status != approved")
    km = (p.get("knowledge_match") or {}).get("status")
    if km in BLOCKED_KM:
        errs.append(f"{cid}: km.status={km} is blocked")
    prov = p.get("provenance") or []
    if not any(x.get("quote") or x.get("paraphrase") for x in prov):
        errs.append(f"{cid}: no provenance quote/paraphrase")
    rt = p.get("relation_type")
    if rt not in types:
        errs.append(f"{cid}: relation_type {rt!r} outside controlled vocabulary")
    expected = inverse.get(rt)
    got = p.get("inverse_relation_type")
    if expected and got not in (None, expected):
        errs.append(f"{cid}: inverse_relation_type must be {expected!r}")
    if not expected and got:
        errs.append(f"{cid}: relation_type {rt!r} has no inverse but got {got!r}")
    if not p.get("evidence_ref") and not rel.get("evidence_refs"):
        errs.append(f"{cid}: no evidence_ref/claim_id binding")
    if p.get("review_status") != "evidence_backed_relation":
        errs.append(f"{cid}: review_status != evidence_backed_relation")
    if p.get("relation_source") != "explicit":
        errs.append(f"{cid}: relation_source != explicit")
    sp = ROOT / p.get("source_path", "")
    tp = ROOT / p.get("target_path", "")
    if card_unit_id(sp) != p.get("source_ref"):
        errs.append(f"{cid}: source endpoint missing or unit_id mismatch ({p.get('source_ref')})")
    if card_unit_id(tp) != p.get("target_ref"):
        errs.append(f"{cid}: target endpoint missing or unit_id mismatch ({p.get('target_ref')})")
    if p.get("source_ref") == p.get("target_ref"):
        errs.append(f"{cid}: self relation")
    return errs


def plan_rows(rows: list[dict], batch_ids: list[str]) -> list[dict]:
    """累积全集：账本里已 applied 的 relation + 本批 pending relation。"""
    wanted = set(batch_ids)
    for r in rows:
        if r.get("candidate_type") == "relation" and r.get("state") == "applied" \
                and r.get("target_ref") == TARGET:
            wanted.add(r["candidate_id"])
    by_id = {r["candidate_id"]: r for r in rows}
    return [by_id[c] for c in sorted(wanted) if c in by_id]


def relation_items(rel: dict) -> dict:
    """把账本 payload 渲染成 KU frontmatter.relations 的一条。"""
    p = rel["payload"]
    item = {
        "relation_type": p["relation_type"],
        "target": p["target_ref"],
        "target_type": p["target_type"],
    }
    for k in ("inverse_relation_type", "evidence_ref", "confidence",
              "relation_source", "review_status"):
        if p.get(k) is not None:
            item[k] = p[k]
    item["note"] = f"candidate_id={rel['candidate_id']}; {p.get('note') or 'Agent 审查端点、方向与证据范围后写入'}"
    return item


def build_plan(plan: list[dict]) -> dict[str, list[dict]]:
    """approved exact apply plan：源卡路径 -> 该卡应承载的全部 relations 条目。"""
    out: dict[str, list[dict]] = {}
    for rel in plan:
        p = rel["payload"]
        out.setdefault(p["source_path"], []).append(relation_items(rel))
    for path in out:
        out[path].sort(key=lambda x: (x["relation_type"], x["target"]))
    return out


def strip_managed_block(text: str) -> str:
    """幂等：移除本执行器此前写入的 relations 托管块。"""
    if MARKER_BEGIN in text:
        head, tail = text.split(MARKER_BEGIN, 1)
        if MARKER_END in tail:
            tail = tail.split(MARKER_END, 1)[1].lstrip("\n")
        else:
            tail = ""
        text = head.rstrip() + "\n" + (tail if tail.strip() else "")
    return text


def render_card_block(items: list[dict]) -> str:
    body = yaml.safe_dump({"relations": items}, allow_unicode=True,
                          sort_keys=False, default_flow_style=False)
    return MARKER_BEGIN + "\n" + body + MARKER_END + "\n"


def write_cards(plan_map: dict[str, list[dict]], dry_run: bool) -> list[str]:
    changed = []
    for rel_path, items in sorted(plan_map.items()):
        path = ROOT / rel_path
        before = path.read_text(encoding="utf-8")
        stripped = strip_managed_block(before)
        after = stripped.rstrip() + "\n" + render_card_block(items)
        if after == before:
            continue
        changed.append(rel_path)
        if not dry_run:
            path.write_text(after, encoding="utf-8", newline="\n")
    return changed


def cleanup_orphan_cards(plan_map: dict[str, list[dict]], dry_run: bool) -> list[str]:
    """全量重建语义：此前托管过、现在已不在 plan 里的卡要清掉托管块。"""
    cleaned = []
    for path in sorted((ROOT / "04-knowledge").glob("*/*.yaml")):
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        if MARKER_BEGIN not in text:
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel in plan_map:
            continue
        cleaned.append(rel)
        if not dry_run:
            path.write_text(strip_managed_block(text).rstrip() + "\n",
                            encoding="utf-8", newline="\n")
    return cleaned


def rebuild_index(plan: list[dict], inverse: dict, dry_run: bool) -> str:
    relations = []
    derived = []
    for rel in plan:
        p = rel["payload"]
        row = {
            "candidate_id": rel["candidate_id"],
            "source_ref": p["source_ref"],
            "source_path": p["source_path"],
            "source_type": p["source_type"],
            "relation_type": p["relation_type"],
            "target_ref": p["target_ref"],
            "target_path": p["target_path"],
            "target_type": p["target_type"],
            "review_status": p["review_status"],
            "relation_source": p["relation_source"],
            "state": "applied",
        }
        for k in ("inverse_relation_type", "evidence_ref", "confidence"):
            if p.get(k) is not None:
                row[k] = p[k]
        relations.append(row)
        inv = p.get("inverse_relation_type") or inverse.get(p["relation_type"])
        if inv:
            derived.append({
                "from_ref": p["target_ref"],
                "relation_type": inv,
                "to_ref": p["source_ref"],
                "derived_from": rel["candidate_id"],
                "derived": True,
            })
    doc = {
        "version": 1,
        "authority": "R2 projection - rebuildable; source of truth is KU frontmatter.relations",
        "notice": INDEX_NOTICE,
        "rebuilt_at": TODAY,
        "relation_count": len(relations),
        "derived_edge_count": len(derived),
        "relations": relations,
        "derived_edges": derived,
    }
    text = yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, default_flow_style=False)
    if not dry_run:
        INDEX.write_text(text, encoding="utf-8", newline="\n")
    return text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    if not args.dry_run and not args.apply:
        ap.error("need --dry-run or --apply")

    types, inverse = load_vocab()
    rows = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
    by_id = {r["candidate_id"]: r for r in rows}
    batch_ids = [r["candidate_id"] for r in rows
                 if r["state"] == "pending" and r["candidate_type"] == "relation"]
    print("pending relation ids: %d" % len(batch_ids))

    # 1) 逐条机械校验（Agent 语义裁决已在账本，脚本只校验）
    all_errs: list[str] = []
    for cid in batch_ids:
        all_errs.extend(validate(by_id[cid], types, inverse))
    if all_errs:
        print("VALIDATION FAILED:")
        for e in all_errs:
            print("  -", e)
        return 2
    print("validation OK: %d relations (endpoints / inverse / evidence / review_status / source)" % len(batch_ids))

    # 2) approved exact apply plan（累积全集，全量重建语义）
    plan = plan_rows(rows, batch_ids)
    plan_map = build_plan(plan)
    index_text = rebuild_index(plan, inverse, dry_run=True)
    preview_index = B / "render-REL-preview-index.yml"
    preview_index.write_text(index_text, encoding="utf-8", newline="\n")
    (B / "render-REL-preview-plan.jsonl").write_text(
        "\n".join(json.dumps({"source_path": k, "relations": v}, ensure_ascii=False)
                  for k, v in sorted(plan_map.items())) + "\n",
        encoding="utf-8", newline="\n")

    print("plan: %d relations -> %d source cards; index relation_count=%d derived=%d"
          % (len(plan), len(plan_map),
             len(yaml.safe_load(index_text)["relations"]),
             len(yaml.safe_load(index_text)["derived_edges"])))
    for rel_path, items in sorted(plan_map.items()):
        print("  %-45s +%d relation(s)" % (rel_path, len(items)))

    if args.dry_run:
        changed = write_cards(plan_map, dry_run=True)
        orphans = cleanup_orphan_cards(plan_map, dry_run=True)
        print("DRY-RUN diff: cards to change=%d, orphan blocks to remove=%d"
              % (len(changed), len(orphans)))
        for c in changed:
            print("   M", c)
        for c in orphans:
            print("   CLEAN", c)
        print("DRY-RUN: no ledger / card / index write.")
        return 0

    # 3) 写回：先同步 -> guard -> 落卡 + 重建索引 -> 账本 -> 同步 -> 门禁
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    sync_counts(rows, manifest)
    if not run_guard(batch_ids):
        print("ABORT: guard DENY")
        return 3

    changed = write_cards(plan_map, dry_run=False)
    orphans = cleanup_orphan_cards(plan_map, dry_run=False)
    rebuild_index(plan, inverse, dry_run=False)
    print("applied: cards changed=%d, orphan blocks removed=%d, index rebuilt"
          % (len(changed), len(orphans)))

    for cid in batch_ids:
        r = by_id[cid]
        r["state"] = "applied"
        r["target_ref"] = TARGET
        r["updated_at"] = TODAY
        d = r.setdefault("decision", {})
        d["status"] = "approved"
        d["reason"] = ("Agent 逐条审查端点、方向、relation_type 与证据范围；"
                       "按 relation-governance.md 类型化写回（changeset RD，常驻受控执行器）")
        d["decided_by"] = "Agent"
        d["decided_at"] = TODAY
    write_ledger(rows)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    counts = sync_counts(rows, manifest)
    print("ledger counts:", dict(counts))
    if not gates():
        print("ABORT: gates FAILED")
        return 4
    print("REL APPLY OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
