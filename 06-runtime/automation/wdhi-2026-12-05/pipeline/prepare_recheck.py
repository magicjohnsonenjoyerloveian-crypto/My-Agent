"""RC 提案：对剩余 pending 候选做「当前全库」重查重，产出逐条审阅材料。

背景：pending 里的 undetermined / potential_duplicate 的 km.notes 多为库里只有
48/49/65/116 张卡时写下的结论（「未发现对应已建对象」）。如今全库 3423 张卡，
这些结论已过时，必须重跑匹配后再由 Agent 逐条语义裁决。

只读脚本：不写账本、不写知识卡。产物写在 06-runtime/automation/wdhi-2026-12-05/：
  proposal-recheck.jsonl   全量提案数据
  review-RC-N.txt          每批 100 项的审阅材料
  ids-RC-N.txt             每批 candidate_id
  recheck-stats.txt        命中率与分布统计

用法: python pipeline/prepare_recheck.py
"""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
B = ROOT / "06-runtime/automation/wdhi-2026-12-05"
PKG = ROOT / "03-processing/2026-margolin-world-design-history-i"
LEDGER = PKG / "candidate-ledger.jsonl"
BATCH = 100

PUNC = re.compile(r"[\s\(\)（）\[\]【】《》〈〉「」『』“”‘’·,，.。:：;；!！?？\-—_/\\'\"|]+")
PAREN = re.compile(r"[（(][^）)]*[）)]")


def unquote(s: str) -> str:
    s = s.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return s.strip()


def norm(s) -> str:
    if not s:
        return ""
    s = PAREN.sub("", str(s))
    return PUNC.sub("", s).lower()


def load_cards():
    """全库知识卡索引：label + label_alt + citation/locator。逐行解析，不用内联正则。"""
    cards = []
    for p in sorted((ROOT / "04-knowledge").rglob("*.yaml")):
        if p.name == "types.yaml":
            continue
        label, alts, cites, locs = None, [], [], []
        for line in p.read_text(encoding="utf-8").splitlines():
            t = line.strip()
            if t.startswith("label:") and label is None:
                label = unquote(t[len("label:"):])
            elif t.startswith("- value:") or t.startswith("value:"):
                alts.append(unquote(t.split("value:", 1)[1]))
            elif t.startswith("- citation:") or t.startswith("citation:"):
                cites.append(unquote(t.split("citation:", 1)[1]))
            elif t.startswith("locator:"):
                locs.append(unquote(t[len("locator:"):]))
        if label:
            cards.append(dict(
                dir=p.parent.name, file=p.name, label=label, alts=alts,
                cites=cites, locs=locs,
                path=str(p.relative_to(ROOT)).replace("\\", "/"),
            ))
    return cards


def match_strength(label: str, card: dict) -> int:
    a, b = norm(label), norm(card["label"])
    if not a or not b:
        return 0
    if a == b:
        return 3
    if len(a) >= 4 and (a in b or b in a):
        return 2
    for alt in card["alts"]:
        d = norm(alt)
        if d and (a == d or (len(a) >= 4 and (a in d or d in a))):
            return 2
    return 0


def km_of(r):
    return ((r.get("payload") or {}).get("knowledge_match") or {}).get("status") or r.get("km_status") or "none"


def ut_of(r):
    return (r.get("payload") or {}).get("unit_type") or r.get("unit_type") or "none"


def locator_of(r):
    pl = r.get("payload") or {}
    for p in (pl.get("provenance") or []):
        if p.get("locator"):
            return str(p["locator"])
        if p.get("evidence_ref"):
            return str(p["evidence_ref"])
    for p in (pl.get("source_block_refs") or []):
        return "block:" + str(p)
    return ""


def main():
    rows = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
    by_id = {r["candidate_id"]: r for r in rows}
    pend = [r for r in rows if r.get("state") == "pending"]

    cards = load_cards()
    applied = [r for r in rows if r.get("state") == "applied"]
    applied_idx = [{
        "cid": r["candidate_id"],
        "label": (r.get("payload") or {}).get("label") or r.get("label") or "",
        "unit": ut_of(r),
        "target": r.get("target_ref"),
    } for r in applied]

    # 同源 citation 索引
    by_cite = defaultdict(list)
    for c in cards:
        for cite in c["cites"]:
            by_cite[norm(cite)].append(c)

    # 排序：同类聚在一起，便于逐条审阅
    pend.sort(key=lambda r: (r.get("candidate_type") or "", km_of(r), ut_of(r), r["candidate_id"]))

    proposals = []
    stats = Counter()
    dist = Counter()
    for r in pend:
        pl = r.get("payload") or {}
        k = pl.get("knowledge_match") or {}
        cid = r["candidate_id"]
        ctype = r.get("candidate_type") or ""
        km, ut = km_of(r), ut_of(r)
        label = pl.get("label") or r.get("label") or ""
        loc = locator_of(r)
        dist[(ctype, km, ut)] += 1

        hits = []
        if label and ctype != "relation":
            for c in cards:
                s = match_strength(label, c)
                if s:
                    hits.append((s, c))
            hits.sort(key=lambda x: (-x[0], x[1]["label"]))

        ledger_hits = []
        if label:
            for a in applied_idx:
                al = norm(a["label"])
                if not al:
                    continue
                nl = norm(label)
                if nl and (nl == al or (len(nl) >= 4 and (nl in al or al in nl))):
                    ledger_hits.append(a)

        # km.target_refs 解析：cand-xxx 查当前 state/target；yaml 路径直接显示
        trefs = []
        for t in (k.get("target_refs") or []):
            t = str(t)
            if t.startswith("cand-"):
                rr = by_id.get(t)
                trefs.append("%s [state=%s target=%s]" % (
                    t, rr.get("state") if rr else "?", rr.get("target_ref") if rr else None))
            else:
                trefs.append(t)
        if r.get("target_ref"):
            trefs.append("ledger.target_ref=" + str(r["target_ref"]))

        # 同源文件卡（按 citation 归一）
        cite_key = norm(re.split(r":L", loc)[0].split("/")[-1]) if loc else ""
        same = by_cite.get(cite_key, []) if cite_key else []

        if ctype == "relation":
            stats["relation-skip"] += 1
        elif hits:
            stats["有全库卡命中"] += 1
        elif ledger_hits:
            stats["仅账本命中"] += 1
        else:
            stats["零命中"] += 1
        if trefs:
            stats["有 target_refs"] += 1

        proposals.append(dict(
            candidate_id=cid, candidate_type=ctype, km=km, unit_type=ut,
            label=label, locator=loc,
            summary=(pl.get("summary") or "")[:200],
            statement_zh=(pl.get("statement_zh") or "")[:200],
            uncertainty=(pl.get("uncertainty") or [])[:3],
            old_km_notes=(k.get("notes") or "")[:300],
            target_refs=trefs,
            decision_status=(r.get("decision") or {}).get("status"),
            card_hits=[{"strength": s, "path": c["path"], "label": c["label"],
                        "alts": c["alts"][:4], "locs": c["locs"][:2]} for s, c in hits[:8]],
            ledger_hits=ledger_hits[:8],
            same_source_cards=[c["label"] for c in same[:8]],
        ))

    with (B / "proposal-recheck.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for p in proposals:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    n = 0
    for i in range(0, len(proposals), BATCH):
        n += 1
        chunk = proposals[i:i + BATCH]
        ids = [p["candidate_id"] for p in chunk]
        (B / ("ids-RC-%d.txt" % n)).write_text("\n".join(ids) + "\n", encoding="utf-8", newline="\n")
        lines = []
        lines.append("=== RC-%d  %d 项（%s … %s） ===" % (n, len(chunk), ids[0], ids[-1]))
        lines.append("裁决口径：A 关联既有卡(applied_attach) / B 真重复(duplicate_skipped) / "
                     "C 新卡(applied_new) / D 来源线索(applied_lead) / E 暂缓(deferred)")
        lines.append("")
        for j, p in enumerate(chunk, 1):
            lines.append("-" * 78)
            lines.append("[%d] %s  %s/%s  km=%s  unit=%s  decision=%s" % (
                j, p["candidate_id"], p["candidate_type"], p["unit_type"],
                p["km"], p["unit_type"], p["decision_status"]))
            lines.append("  label   : %s" % (p["label"] or "(无)"))
            lines.append("  locator : %s" % (p["locator"] or "(无)"))
            if p["summary"]:
                lines.append("  summary : %s" % p["summary"])
            if p["statement_zh"]:
                lines.append("  statement: %s" % p["statement_zh"])
            if p["uncertainty"]:
                lines.append("  UNC     : %s" % " / ".join(str(x) for x in p["uncertainty"]))
            lines.append("  旧km.notes: %s" % (p["old_km_notes"] or "(无)"))
            if p["target_refs"]:
                lines.append("  target_refs: %s" % " ; ".join(p["target_refs"][:6]))
            lines.append("  A 全库卡命中 %d（强度3=精确 / 2=包含或别名）:" % len(p["card_hits"]))
            for h in p["card_hits"]:
                lines.append("       [%d] %s  label=%s  loc=%s" % (
                    h["strength"], h["path"], h["label"], h["locs"]))
            lines.append("  B 账本 applied 同名 %d:" % len(p["ledger_hits"]))
            for h in p["ledger_hits"]:
                lines.append("       %s  label=%s  unit=%s  target=%s" % (
                    h["cid"], h["label"], h["unit"], h["target"]))
            if p["same_source_cards"]:
                lines.append("  C 同源文件已有卡: %s" % " / ".join(p["same_source_cards"]))
            lines.append("  → 裁决: ____  理由: ____")
        lines.append("")
        (B / ("review-RC-%d.txt" % n)).write_text("\n".join(lines), encoding="utf-8", newline="\n")
        print("RC-%d: %d 项 -> review-RC-%d.txt (%d 行)" % (n, len(chunk), n, len(lines)))

    report = []
    report.append("全库卡片数 %d | 账本 applied %d | pending %d | 批数 %d" % (
        len(cards), len(applied), len(pend), n))
    report.append("")
    report.append("命中统计:")
    for k2, v in stats.most_common():
        report.append("  %-20s %d" % (k2, v))
    report.append("")
    report.append("分布 (candidate_type / km / unit_type):")
    for k2, v in dist.most_common():
        report.append("  %-14s %-20s %-14s %d" % (k2[0], k2[1], k2[2], v))
    (B / "recheck-stats.txt").write_text("\n".join(report) + "\n", encoding="utf-8", newline="\n")
    print()
    print("\n".join(report))


if __name__ == "__main__":
    main()
