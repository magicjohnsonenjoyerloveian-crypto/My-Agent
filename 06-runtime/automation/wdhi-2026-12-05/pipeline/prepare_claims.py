"""Prepare claim/evidence proposals (changeset AK).

Reads the candidate ledger, emits:
  proposal-AK.jsonl   one line per candidate, with a SUGGESTED type (clue only)
  review-AK-N.txt     human-readable review material, 4 parts
  ids-AK-N.txt        candidate ids for each part (used by apply_claims.py)

IMPORTANT: suggested_type / suggested_kind are CLUES only, never adjudications.
Final values come from Agent per-item review via overrides-AK-N.json.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
B = ROOT / "06-runtime/automation/wdhi-2026-12-05"
LEDGER = ROOT / "03-processing/2026-margolin-world-design-history-i/candidate-ledger.jsonl"

SIZES = [100, 100, 100, 111]  # part 4 = claim 91 + evidence 20

HIST = ["设计史", "学界", "研究者", "综述", "文献介绍", "编史", "教材", "课程",
        "著作", "书目", "研究状况", "学科", "史家", "史料"]
EVAL = ["最重要", "杰出", "卓越", "优秀", "失败", "质量", "批评", "评价", "优劣", "成功之处"]
CONT = ["争议", "存疑", "待考", "一说", "尚待", "有分歧", "未能确定", "不确定"]
SYNT = ["既", "也从", "从", "到", "总体", "整体", "趋势", "不断", "扩展", "比较",
        "与", "不同", "并存", "跨", "综合", "一系列"]
INTP = ["因为", "所以", "意味着", "理解为", "源于", "导致", "推动", "使得",
        "把", "作为", "反映", "表明", "由此", "归因"]


def suggest_claim(statement: str, unc: list[str]) -> tuple[str, str]:
    blob = statement + " " + " ".join(unc)
    for k in CONT:
        if k in blob:
            return "contested_claim", "UNC/命题含存疑词「%s」" % k
    for k in EVAL:
        if k in blob:
            return "evaluative_claim", "含评价词「%s」" % k
    for k in HIST:
        if k in blob:
            return "historiographic_claim", "含学科史/研究状况词「%s」" % k
    for k in SYNT:
        if k in statement:
            return "synthetic_claim", "含跨段概括标记「%s」" % k
    for k in INTP:
        if k in statement:
            return "interpretive_claim", "含解释/因果标记「%s」" % k
    return "factual_claim", "无上述标记，按直书事实兜底"


def suggest_lead(statement: str, label: str) -> tuple[str, str]:
    blob = statement + " " + label
    if any(k in blob for k in ("书目", "综述", "文献", "网络资料", "访问日期")):
        return "bibliographic_hint", "书目/综述/网络资料线索"
    if any(k in blob for k in ("图版", "转录", "图注", "封面", "来源证据")):
        return "source_claim", "图版/图注/出处证据"
    return "basic_fact", "一般来源线索"


def short(p: str, n: int = 58) -> str:
    s = p or ""
    return s if len(s) <= n else s[:n] + "…"


def main() -> None:
    rows = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
    claims, leads = [], []
    for r in rows:
        if r.get("state") != "pending":
            continue
        ct = r.get("candidate_type")
        pl = r.get("payload") or {}
        km = (pl.get("knowledge_match") or {}).get("status")
        if ct == "claim":
            claims.append(r)
        elif ct == "evidence" and km == "novel":
            leads.append(r)
    claims.sort(key=lambda r: r["candidate_id"])
    leads.sort(key=lambda r: r["candidate_id"])
    print("claim candidates:", len(claims), "| evidence novel:", len(leads))

    proposal = []
    for r in claims + leads:
        pl = r.get("payload") or {}
        pv = (pl.get("provenance") or [{}])[0]
        st = pl.get("statement_zh") or ""
        unc = pl.get("uncertainty") or []
        rec = {
            "candidate_id": r["candidate_id"],
            "candidate_type": r.get("candidate_type"),
            "km_status": (pl.get("knowledge_match") or {}).get("status"),
            "label": pl.get("label"),
            "statement_zh": st,
            "locator": pv.get("locator"),
            "paraphrase": pv.get("paraphrase"),
            "uncertainty": unc,
            "source_block_refs": pl.get("source_block_refs") or [],
            "semantic_unit_refs": pl.get("semantic_unit_refs") or [],
            "provenance": pl.get("provenance") or [],
        }
        if r.get("candidate_type") == "claim":
            t, why = suggest_claim(st, unc)
            rec["suggested_type"] = t
            rec["suggest_basis"] = why
        else:
            k, why = suggest_lead(st, pl.get("label") or "")
            rec["suggested_kind"] = k
            rec["suggest_basis"] = why
        proposal.append(rec)
    (B / "proposal-AK.jsonl").write_text(
        "\n".join(json.dumps(d, ensure_ascii=False) for d in proposal) + "\n",
        encoding="utf-8", newline="\n",
    )

    # split: claim 390+1 into first 3 parts of 100, rest + leads into part 4
    parts = [claims[0:100], claims[100:200], claims[200:300], claims[300:] + leads]
    by_id = {d["candidate_id"]: d for d in proposal}
    for i, part in enumerate(parts, 1):
        ids = [r["candidate_id"] for r in part]
        (B / ("ids-AK-%d.txt" % i)).write_text("\n".join(ids) + "\n", encoding="utf-8", newline="\n")
        out = ["### AK-%d · 共 %d 项（claim %d / evidence %d）" % (
            i, len(part),
            sum(1 for r in part if r.get("candidate_type") == "claim"),
            sum(1 for r in part if r.get("candidate_type") == "evidence")),
            "建议值仅为线索，最终以逐条审阅为准；未列入 overrides 的项视为审阅通过。", ""]
        for j, r in enumerate(part, 1):
            d = by_id[r["candidate_id"]]
            tag = d.get("suggested_type") or d.get("suggested_kind")
            out.append("[%03d] %s | %s | km=%s" % (j, d["candidate_id"], tag, d["km_status"]))
            out.append("  S: %s" % short(d["statement_zh"], 96))
            if d["label"] and d["label"] != d["statement_zh"]:
                out.append("  L: %s" % short(d["label"], 60))
            out.append("  P: %s | U: %s" % (short(d["locator"], 62), short("；".join(d["uncertainty"]), 70)))
            out.append("")
        (B / ("review-AK-%d.txt" % i)).write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
        print("part %d: %d items -> review-AK-%d.txt (%d lines)" % (i, len(part), i, len(out)))

    from collections import Counter
    print("suggested claim_type:", dict(Counter(d["suggested_type"] for d in proposal if "suggested_type" in d)))
    print("suggested lead_kind :", dict(Counter(d["suggested_kind"] for d in proposal if "suggested_kind" in d)))


if __name__ == "__main__":
    main()
