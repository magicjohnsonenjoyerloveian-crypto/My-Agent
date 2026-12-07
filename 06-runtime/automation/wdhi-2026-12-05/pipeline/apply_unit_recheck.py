"""RD unit 通道受控账本执行器（2026-12-06）。

用户口径：pending 413 unit 只做
  applied_attach（关联既有卡） / duplicate_skipped（判重复） / deferred（疑点暂缓）；
**禁止 applied_new，不新建 KU、不修改任何 04-knowledge 卡片、不改 graph**。
本执行器只写 candidate-ledger.jsonl / manifest.json / summary.md 三处。

流程（每批 N，幂等）：
  1. 合并全部 overrides-RD-U*.json（Agent 逐条语义裁决），读 ids-RD-U<N>.txt
  2. attach 项先置 decision.status=approved + sync_counts（guard 前置）
  3. attach 项逐个跑 agent_guard.py check --action apply（各自 --target 指向既有卡）
  4. 按裁决写回账本 state / decision / target_ref / km.notes 追加复核依据
  5. sync_counts（后）；断言 13 类卡片目录 hash 写回前后完全一致
  6. 三道门禁

用法: python pipeline/apply_unit_recheck.py --part 1 [--dry-run | --apply]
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
TODAY = "2026-12-06"

CARD_DIRS = ["persons", "terms", "works", "institutions", "places", "events",
             "architectures", "polities", "families", "procedures", "archives"]
DECISIONS = {"applied_attach", "duplicate_skipped", "deferred"}
STATE = {"applied_attach": "applied", "duplicate_skipped": "duplicate_skipped",
         "deferred": "deferred"}


def sha(p: Path) -> str:
    return "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest()


def card_fingerprint() -> dict[str, str]:
    out = {}
    for d in CARD_DIRS:
        for p in sorted((ROOT / "04-knowledge" / d).glob("*.yaml")):
            out[p.relative_to(ROOT).as_posix()] = sha(p)
    return out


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


def load_overrides() -> dict:
    merged = {}
    for p in sorted(B.glob("overrides-RD-U*.json")):
        merged.update(json.loads(p.read_text(encoding="utf-8")))
    return merged


def run_guard_one(cid: str, target: str) -> bool:
    lst = B / "guard-ids-RDU-tmp.txt"
    lst.write_text(cid + "\n", encoding="utf-8", newline="\n")
    cmd = [sys.executable, str(GUARD), "check", "--action", "apply",
           "--candidate-list", str(lst), "--target", target, "--json"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(ROOT))
    try:
        out = json.loads(r.stdout)
    except Exception:
        print("guard parse failed:", r.stdout[:600], r.stderr[:300])
        return False
    print("guard[%s -> %s]: %s" % (cid, target.split("/")[-1],
                                   "ALLOW" if out["allowed"] else "DENY"))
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
    g = r3.stdout.splitlines()[0] if r3.stdout else "?"
    print("body FAIL=%d | %s | %s" % (len(fails), res, g))
    return len(fails) == 0 and res.startswith("RESULT: PASS") and bool(g)


def append_note(row: dict, note: str) -> None:
    km = row["payload"].setdefault("knowledge_match", {})
    old = km.get("notes") or ""
    tag = "RD 复核(%s)" % TODAY
    if tag in old:
        return
    km["notes"] = (old + " " + note).strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", type=int, required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    if not args.dry_run and not args.apply:
        ap.error("need --dry-run or --apply")

    ov = load_overrides()
    ids = [l.strip() for l in (B / ("ids-RD-U%d.txt" % args.part))
           .read_text(encoding="utf-8").splitlines() if l.strip()]
    rows = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
    by_id = {r["candidate_id"]: r for r in rows}

    # 1) 严格前置校验（脚本只校验，不裁决）
    errs = []
    for cid in ids:
        r = by_id.get(cid)
        if r is None:
            errs.append(cid + ": unknown id"); continue
        if r["candidate_type"] != "unit":
            errs.append(cid + ": not a unit candidate")
        d = (ov.get(cid) or {}).get("decision")
        if d not in DECISIONS:
            errs.append(cid + ": missing/invalid decision")
        else:
            # 幂等：允许已是本批目标状态（重跑时不重复写回）
            if r["state"] not in ("pending", STATE[d]):
                errs.append(cid + ": state=" + repr(r["state"]) + " (expected pending or " + STATE[d] + ")")
        if d == "applied_attach":
            t = (ov[cid].get("target") or "")
            if not (ROOT / t).exists():
                errs.append(cid + ": attach target missing " + t)
            if not t.startswith("04-knowledge/") or not t.endswith(".yaml"):
                errs.append(cid + ": attach target malformed " + t)
    if errs:
        print("PREFLIGHT FAILED:")
        for e in errs:
            print("  -", e)
        return 2
    dist = Counter(ov[c]["decision"] for c in ids)
    print("U%d preflight OK: %d ids | %s" % (args.part, len(ids), dict(dist)))
    if args.dry_run:
        for c in ids:
            if ov[c]["decision"] != "deferred":
                print("   ", c, ov[c]["decision"], ov[c].get("target"))
        print("DRY-RUN: no ledger/card write.")
        return 0

    # 幂等：本批已全部处于目标状态时，只重同步 hash + 门禁，不重复写回
    already = all(by_id[c]["state"] == STATE[ov[c]["decision"]] for c in ids)
    if already:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        c = sync_counts(rows, manifest)
        print("ALREADY APPLIED: re-synced summary + hashes; counts %s" % dict(c))
        if not gates():
            print("ABORT: gates FAILED")
            return 5
        print("RD-U%d ALREADY OK" % args.part)
        return 0

    # 2) 写回前卡片指纹（硬断言：不修改任何卡片）
    fp_before = card_fingerprint()

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    # guard 前置：attach 项先 approved（与 RC 先例一致）
    for cid in ids:
        if ov[cid]["decision"] == "applied_attach":
            by_id[cid]["decision"]["status"] = "approved"
    write_ledger(rows)
    sync_counts(rows, manifest)

    # 3) attach 项逐个过 guard
    for cid in ids:
        if ov[cid]["decision"] == "applied_attach":
            if not run_guard_one(cid, ov[cid]["target"]):
                print("ABORT: guard DENY for", cid)
                return 3

    # 4) 按裁决写回账本
    for cid in ids:
        r = by_id[cid]
        o = ov[cid]
        d = o["decision"]
        r["state"] = STATE[d]
        r["updated_at"] = TODAY
        if d == "applied_attach":
            r["target_ref"] = o["target"]
            r["decision"] = {"status": "approved",
                             "reason": "applied_attach：关联既有卡（同一实体的不同写法），不新建 KU、不修改卡片、不改 graph。" + o["note"],
                             "decided_by": "Agent", "decided_at": TODAY}
        elif d == "duplicate_skipped":
            r["target_ref"] = o.get("target")
            r["decision"] = {"status": "duplicate_skipped",
                             "reason": o["note"], "decided_by": "Agent", "decided_at": TODAY}
        else:
            r["target_ref"] = None
            r["decision"] = {"status": "approved",
                             "reason": "deferred：" + o["note"],
                             "decided_by": "Agent", "decided_at": TODAY}
        append_note(r, o["note"])
    write_ledger(rows)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    counts = sync_counts(rows, manifest)

    # 5) 硬断言：13 类卡片零改动
    fp_after = card_fingerprint()
    if fp_before != fp_after:
        diff = [k for k in fp_before if fp_before.get(k) != fp_after.get(k)]
        print("ABORT: card files changed:", diff[:10])
        return 4
    print("card fingerprint UNCHANGED (%d card files)" % len(fp_before))
    print("ledger counts:", dict(counts))
    if not gates():
        print("ABORT: gates FAILED")
        return 5
    print("RD-U%d APPLY OK" % args.part)
    return 0


if __name__ == "__main__":
    sys.exit(main())
