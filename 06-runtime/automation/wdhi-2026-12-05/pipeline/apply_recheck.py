"""RC 重查重写回器（路线 A 延续：证据候选 -> 来源线索台账）。

承接 AK-CE：claim 进 claim-registry.yml，intake 的 evidence 来源线索进
04-knowledge/quality/source-lead-log.jsonl（不建 KU、不进 graph、不碰 13 类统计）。

流程（每批 N，镜像 apply_claims.py，但顺序无关、幂等）：
  1. 合并全部 overrides-RC-*.json（Agent 逐条语义裁决）；读 ids-RC-N.txt
  2. 本批 ids 置 decision=approved + state=pending；如需 km 复核则改判
     payload.knowledge_match.status（旧值记入 notes），sync_counts
  3. guard check --action apply（仅 applied_lead 子集，target=source-lead-log.jsonl）
  4. 全量重建 source-lead-log.jsonl = AK-CE 基线 20 行 + 账本里所有
     state=applied 且 target_ref=本台账的 RC 候选（排除基线 id） ∪ 本批
     applied_lead；lead_id 重编号，幂等
  5. 写回最终 state + target_ref，sync_counts
  6. 三道门禁（body / processing / graph）

裁决 decision 取值：
  applied_lead        写一行来源线索，state=applied，target_ref=台账
  duplicate_skipped   真重复，state=duplicate_skipped，不写产物
  deferred            暂缓，state=deferred，不写产物
  applied_attach      关联既有卡，state=applied，target_ref=既有卡路径，不写新卡
  applied_new         预留（本通道不建 KU；遇到则 ABORT 提示另走 unit writer）

用法: python pipeline/apply_recheck.py --part 1 [--dry-run]
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
B = ROOT / "06-runtime/automation/wdhi-2026-12-05"
PKG = ROOT / "03-processing/2026-margolin-world-design-history-i"
LEDGER = PKG / "candidate-ledger.jsonl"
MANIFEST = PKG / "manifest.json"
SUMMARY = PKG / "summary.md"
GUARD = ROOT / "scripts/agent_guard.py"
LEADLOG = ROOT / "04-knowledge/quality/source-lead-log.jsonl"
BASELINE = B / "source-lead-log-AKCE-baseline.jsonl"
TARGET_LEAD = "04-knowledge/quality/source-lead-log.jsonl"
TODAY = "2026-12-06"

LEAD_NOTICE = "源文出处线索留痕，非 verify 证据包；未跑外部核验。"
KINDS = {"bibliographic_hint", "source_claim", "basic_fact"}
DECISIONS = {"applied_lead", "duplicate_skipped", "deferred", "applied_attach", "applied_new"}
STATE_TARGET = {
    "applied_lead": "applied",
    "applied_attach": "applied",
    "applied_new": "applied",
    "duplicate_skipped": "duplicate_skipped",
    "deferred": "deferred",
}
DECISION = {
    "status": "approved",
    "reason": "Agent 逐条语义裁决（RC 全库重查重；evidence 按路线 A 记来源线索）",
    "decided_by": "Agent",
    "decided_at": TODAY,
}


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


def load_ids(part: int) -> list[str]:
    return [l.strip() for l in (B / ("ids-RC-%d.txt" % part)).read_text(encoding="utf-8").splitlines() if l.strip()]


def load_overrides() -> dict:
    """合并全部 overrides-RC-*.json，保证倒序重跑也能拿到 lead_kind。"""
    merged = {}
    for p in sorted(B.glob("overrides-RC-*.json")):
        merged.update(json.loads(p.read_text(encoding="utf-8")))
    return merged


def decision_of(ov: dict) -> str:
    d = ov.get("decision", "applied_lead")
    assert d in DECISIONS, "bad decision %r" % d
    return d


def locator_of(r: dict) -> str:
    prov = (r.get("payload") or {}).get("provenance") or []
    for p in prov:
        if p.get("locator"):
            return str(p["locator"])
    return ""


def baseline_rows() -> list[dict]:
    return [json.loads(l) for l in BASELINE.read_text(encoding="utf-8").splitlines() if l.strip()]


def build_leads(rows: list[dict], overrides: dict, batch_ids: list[str]) -> list[dict]:
    """全量重建：基线 20 行 + 账本所有 RC 通道 applied 项 ∪ 本批 applied_lead。"""
    base = baseline_rows()
    base_ids = {r["candidate_id"] for r in base}
    by_id = {r["candidate_id"]: r for r in rows}
    batch_set = set(batch_ids)

    # 收集需要进入台账的 candidate_id
    wanted = set()
    for r in rows:
        if r.get("state") == "applied" and r.get("target_ref") == TARGET_LEAD \
                and r["candidate_id"] not in base_ids:
            wanted.add(r["candidate_id"])
    for cid in batch_ids:
        if decision_of(overrides.get(cid, {})) == "applied_lead":
            wanted.add(cid)

    leads = list(base)  # 基线保持原有 lead_id / 内容
    for cid in sorted(wanted):
        ov = overrides.get(cid, {})
        d = by_id.get(cid)
        if d is None:
            raise KeyError("candidate not in ledger: %s" % cid)
        kind = ov.get("lead_kind")
        assert kind in KINDS, "%s: lead_kind %r not in %s" % (cid, kind, KINDS)
        pl = d.get("payload") or {}
        leads.append({
            "lead_id": "",  # 稍后重编号
            "candidate_id": cid,
            "kind": kind,
            "statement_zh": pl.get("statement_zh") or "",
            "locator": locator_of(d),
            "related_unit_refs": ov.get("related_unit_refs", []),
            "uncertainty": pl.get("uncertainty") or [],
            "notice": LEAD_NOTICE,
            "state": "applied",
        })
    # 重编号：基线保留原 id（sll-0001..0020），新增从 21 起；断言基线 id 连续
    base_n = len(base)
    for i, r in enumerate(leads):
        if i >= base_n:
            r["lead_id"] = "sll-%04d" % (i + 1)
    ids = [r["lead_id"] for r in leads]
    assert len(ids) == len(set(ids)), "duplicate lead_id after rebuild"
    return leads


def render(leads: list[dict], dry_run: bool) -> None:
    text = "\n".join(json.dumps(l, ensure_ascii=False) for l in leads) + ("\n" if leads else "")
    if dry_run:
        (B / "render-RC-preview-leads.jsonl").write_text(text, encoding="utf-8", newline="\n")
        print("dry-run: preview written (%d rows)" % len(leads))
        return
    LEADLOG.write_text(text, encoding="utf-8", newline="\n")
    print("source-lead-log.jsonl rebuilt: %d rows (baseline 20 + RC %d)" % (len(leads), len(leads) - 20))


def run_guard(ids: list[str], target: str) -> bool:
    if not ids:
        return True
    lst = B / "guard-ids-RC-tmp.txt"
    lst.write_text("\n".join(ids) + "\n", encoding="utf-8", newline="\n")
    cmd = [sys.executable, str(GUARD), "check", "--action", "apply",
           "--candidate-list", str(lst), "--target", target, "--json"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(ROOT))
    try:
        out = json.loads(r.stdout)
    except Exception:
        print("guard parse failed:", r.stdout[:800], r.stderr[:400])
        return False
    print("guard[%s]: %s (%d ids)" % (target.split("/")[-1], "ALLOW" if out["allowed"] else "DENY", len(ids)))
    if not out["allowed"]:
        for x in out["reasons"]:
            print("   -", x)
    return out["allowed"]


def gates() -> bool:
    r1 = subprocess.run([sys.executable, "scripts/validate_body_template.py"],
                        capture_output=True, text=True, cwd=str(ROOT))
    fails = [l for l in r1.stdout.splitlines() if l.startswith("FAIL")]
    r2 = subprocess.run([sys.executable, "scripts/validate_processing_package.py", str(PKG.relative_to(ROOT))],
                        capture_output=True, text=True, cwd=str(ROOT))
    res = next((l for l in r2.stdout.splitlines() if l.startswith("RESULT")), "RESULT: ?")
    r3 = subprocess.run([sys.executable, "scripts/build_graph.py"], capture_output=True, text=True, cwd=str(ROOT))
    graph = r3.stdout.splitlines()[0] if r3.stdout else "?"
    print("body FAIL=%d | %s | %s" % (len(fails), res, graph))
    return len(fails) == 0 and res.startswith("RESULT: PASS") and bool(graph)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", type=int, required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--ids-file", default=None,
                    help="自定义本批 id 列表（混合批只跑 evidence 子集时用；其余保持 pending 不动）")
    args = ap.parse_args()
    part = args.part

    overrides = load_overrides()
    rows = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
    by_id = {r["candidate_id"]: r for r in rows}
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if args.ids_file:
        ids = [l.strip() for l in Path(args.ids_file).read_text(encoding="utf-8").splitlines() if l.strip()]
    else:
        ids = load_ids(part)

    # applied_new 本通道不支持，早失败
    bad_new = [c for c in ids if decision_of(overrides.get(c, {})) == "applied_new"]
    if bad_new:
        print("ABORT: applied_new not supported in RC channel (unit writer needed):", bad_new[:5])
        return 3

    decs = Counter(decision_of(overrides.get(c, {})) for c in ids)
    lead_ids = [c for c in ids if decision_of(overrides.get(c, {})) == "applied_lead"]
    print("part %d: ids=%d | decisions=%s | leads=%d | overrides total=%d"
          % (part, len(ids), dict(decs), len(lead_ids), len(overrides)))

    if args.dry_run:
        leads = build_leads(rows, overrides, ids)
        render(leads, True)
        print("kind dist:", dict(Counter(l["kind"] for l in leads[20:])))
        return 0

    def target_state(cid):
        return STATE_TARGET[decision_of(overrides.get(cid, {}))]

    # 幂等：整批已在目标 state -> 只重建 + sync + gates
    if all(by_id[c]["state"] == target_state(c) for c in ids):
        print("idempotent: all %d ids at target state; rebuild + gates only" % len(ids))
        leads = build_leads(rows, overrides, ids)
        render(leads, False)
        sync_counts(rows, manifest)
        return 0 if gates() else 1

    # Step 1: approved + pending + 可选 km 复核
    km_changed = 0
    for cid in ids:
        r = by_id[cid]
        r["decision"] = dict(DECISION)
        r["state"] = "pending"
        ov = overrides.get(cid, {})
        if ov.get("km_recheck"):
            km = (r.get("payload") or {}).get("knowledge_match") or {}
            old = km.get("status")
            km["status"] = ov["km_recheck"]
            km["notes"] = (km.get("notes") or "") + (
                " | RC 复核(%s)：旧 km=%s 系库仅 48–116 张卡时判定，已按当前全库 3423 卡重查重改判为 %s；%s"
                % (TODAY, old, ov["km_recheck"], ov.get("km_note", "")))
            r["payload"]["knowledge_match"] = km
            km_changed += 1
    LEDGER.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
                      encoding="utf-8", newline="\n")
    sync_counts(rows, manifest)
    print("step1 done: km rechecked=%d" % km_changed)

    # Step 2: guard（仅写 quality 层的 applied_lead 子集）
    if not run_guard(lead_ids, TARGET_LEAD):
        print("ABORT: guard DENY, ledger left at pending/approved (recoverable)")
        return 2

    # Step 3: 全量重建
    render(build_leads(rows, overrides, ids), False)

    # Step 4: 最终 state + target_ref
    for cid in ids:
        r = by_id[cid]
        ov = overrides.get(cid, {})
        d = decision_of(ov)
        r["state"] = STATE_TARGET[d]
        if d == "applied_lead":
            r["target_ref"] = TARGET_LEAD
        elif d == "applied_attach":
            r["target_ref"] = ov.get("attach_ref")
        # duplicate_skipped / deferred 不写 target_ref
    LEDGER.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
                      encoding="utf-8", newline="\n")
    final = sync_counts(rows, manifest)
    print("ledger:", dict(final))

    return 0 if gates() else 1


if __name__ == "__main__":
    raise SystemExit(main())
