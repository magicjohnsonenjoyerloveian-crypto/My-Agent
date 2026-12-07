"""RD unit 通道只读提案脚本（2026-12-06）。

用户口径：pending 413 unit 只做
  A applied_attach（关联既有卡） / B duplicate_skipped（判重复） / E deferred（疑点暂缓）；
禁止 applied_new，不新建 KU、不改 3423 卡统计与 graph。

本脚本**不做裁决**，只生成审阅材料：
  - 全库卡片 label / label_alt 命中（沿用 prepare_recheck.py 口径）
  - 更关键的 locator 回查：同/近源行上已 applied 且 target_ref 指向真实卡片的候选
    （旧 km.notes 写于库仅 48–116 卡时，概括名匹配不到后续批次用正式译名建的卡）
  - existing_target 的 target_refs 解析成实际卡片路径
  - 旧 km.notes / UNC / summary

产物：proposal-unit-recheck.jsonl + review-RD-U1..U5.txt + ids-RD-U1..U5.txt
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

TYPE_ORDER = ["publication", "person", "institution", "term", "work",
              "archive", "place", "polity", "architecture", "event", "procedure"]


def norm_label(s: str) -> str:
    return re.sub(r"[（(].*?[)）]|\s+", "", s or "").strip()


def locator_of(r: dict) -> str:
    p = r.get("payload", {})
    for x in (p.get("provenance") or []):
        if x.get("locator"):
            return x["locator"]
    return ""


def loc_key(loc: str) -> tuple[str, int, int]:
    """返回 (文件, 起始行, 结束行)，用于同/近源行回查。"""
    m = re.match(r"^(.*?):L(\d+)(?:-L?(\d+))?$", loc or "")
    if not m:
        return (loc or "", 0, 0)
    return (m.group(1), int(m.group(2)), int(m.group(3) or m.group(2)))


def blocks_of(r: dict) -> set[str]:
    return set(r.get("payload", {}).get("source_block_refs") or [])


def load_cards() -> list[dict]:
    import yaml
    out = []
    for p in sorted((ROOT / "04-knowledge").glob("*/*.yaml")):
        try:
            d = yaml.safe_load(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(d, dict) or not d.get("unit_id"):
            continue
        labels = {str(d.get("label") or "")}
        for a in (d.get("label_alt") or []):
            if isinstance(a, dict) and a.get("value"):
                labels.add(str(a["value"]))
        out.append({"path": p.relative_to(ROOT).as_posix(), "unit_id": d["unit_id"],
                    "label": d.get("label"), "labels": labels,
                    "type": p.parent.name})
    return out


def main() -> None:
    rows = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
    pend = [r for r in rows if r["state"] == "pending" and r["candidate_type"] == "unit"]
    applied = [r for r in rows if r["state"] == "applied"
               and str(r.get("target_ref") or "").startswith("04-knowledge/")
               and str(r.get("target_ref") or "").endswith(".yaml")]
    cards = load_cards()
    by_id = {r["candidate_id"]: r for r in rows}

    # 已 applied 候选按 (文件, 行) 索引
    applied_by_file = defaultdict(list)
    for a in applied:
        f, s, e = loc_key(locator_of(a))
        applied_by_file[f].append((s, e, a))

    out = []
    for r in pend:
        p = r.get("payload", {})
        label = str(p.get("label") or "")
        km = (p.get("knowledge_match") or {})
        loc = locator_of(r)
        f, s, e = loc_key(loc)
        nl = norm_label(label)

        # 1) 卡片 label 命中
        card_hits = []
        for c in cards:
            score = 0
            if label and label == c["label"]:
                score = 3
            elif nl and any(nl == norm_label(x) for x in c["labels"]):
                score = 3
            elif nl and len(nl) >= 4 and any(nl in norm_label(x) for x in c["labels"]):
                score = 2
            if score:
                card_hits.append({"strength": score, "path": c["path"], "label": c["label"]})
        card_hits.sort(key=lambda x: -x["strength"])

        # 2) locator 回查：同文件、行区间重叠的已 applied 候选
        loc_matches = []
        for (s2, e2, a) in applied_by_file.get(f, []):
            overlap = not (e < s2 or e2 < s)
            if not overlap and s2 == 0:
                continue
            if not overlap:
                continue
            ut = a.get("payload", {}).get("unit_type") or a.get("candidate_type")
            same_type = (ut == p.get("unit_type"))
            blocks = bool(blocks_of(r) & blocks_of(a))
            score = 3 if (s == s2 and e == e2 and same_type) else (2 if same_type or blocks else 1)
            loc_matches.append({"strength": score, "candidate_id": a["candidate_id"],
                                "target": a["target_ref"], "label": a.get("payload", {}).get("label"),
                                "unit_type": ut, "same_locator": s == s2 and e == e2,
                                "same_type": same_type, "same_block": blocks})
        loc_matches.sort(key=lambda x: (-x["strength"], x["candidate_id"]))
        loc_matches = loc_matches[:8]

        # 3) existing_target 的 target_refs 解析
        resolved_targets = []
        for t in (km.get("target_refs") or []):
            if isinstance(t, str) and t.startswith("cand-"):
                a = by_id.get(t)
                resolved_targets.append({"ref": t,
                                         "state": a.get("state") if a else "MISSING",
                                         "target": a.get("target_ref") if a else None,
                                         "label": (a.get("payload", {}) or {}).get("label") if a else None,
                                         "unit_type": (a.get("payload", {}) or {}).get("unit_type") if a else None})
            else:
                resolved_targets.append({"ref": t})

        out.append({
            "candidate_id": r["candidate_id"], "unit_type": p.get("unit_type"),
            "label": label, "locator": loc, "summary": p.get("summary") or "",
            "uncertainty": p.get("uncertainty") or [], "km": km.get("status"),
            "km_notes": km.get("notes") or "", "target_refs": km.get("target_refs") or [],
            "resolved_targets": resolved_targets, "card_hits": card_hits[:6],
            "loc_matches": loc_matches,
        })

    # 按类型顺序排列，稳定分批
    out.sort(key=lambda x: (TYPE_ORDER.index(x["unit_type"]) if x["unit_type"] in TYPE_ORDER else 99,
                            x["candidate_id"]))
    (B / "proposal-unit-recheck.jsonl").write_text(
        "\n".join(json.dumps(o, ensure_ascii=False) for o in out) + "\n",
        encoding="utf-8", newline="\n")

    n = len(out)
    parts = (n + BATCH - 1) // BATCH
    for i in range(parts):
        chunk = out[i * BATCH:(i + 1) * BATCH]
        (B / ("ids-RD-U%d.txt" % (i + 1))).write_text(
            "\n".join(o["candidate_id"] for o in chunk) + "\n", encoding="utf-8", newline="\n")
        lines = ["=== RD-U%d  %d 项（%s … %s） ===" % (i + 1, len(chunk),
                 chunk[0]["candidate_id"], chunk[-1]["candidate_id"]),
                 "裁决口径：A 关联既有卡(applied_attach) / B 真重复(duplicate_skipped) / E 暂缓(deferred)",
                 "禁止 applied_new；不新建 KU、不改 3423 卡与 graph。", ""]
        for j, o in enumerate(chunk, 1):
            lines.append("-" * 78)
            lines.append("[%d] %s  %s  km=%s  %s" % (j, o["candidate_id"], o["unit_type"],
                                                     o["km"], o["label"]))
            lines.append("  loc : %s" % o["locator"])
            if o["summary"]:
                lines.append("  sum : %s" % o["summary"][:110])
            if o["uncertainty"]:
                lines.append("  UNC : %s" % " / ".join(x[:70] for x in o["uncertainty"])[:150])
            if o["resolved_targets"]:
                for t in o["resolved_targets"]:
                    lines.append("  TGT : %s -> state=%s target=%s label=%s" %
                                 (t["ref"], t.get("state"), t.get("target"), t.get("label")))
            if o["card_hits"]:
                for h in o["card_hits"][:4]:
                    lines.append("  CARD[%d]: %s  label=%s" % (h["strength"], h["path"], h["label"]))
            else:
                lines.append("  CARD: 0")
            if o["loc_matches"]:
                for h in o["loc_matches"][:5]:
                    lines.append("  LOC [%d]: %s -> %s (%s, label=%s, same_loc=%s/%s/%s)" %
                                 (h["strength"], h["candidate_id"], h["target"], h["unit_type"],
                                  h["label"], h["same_locator"], h["same_type"], h["same_block"]))
            else:
                lines.append("  LOC : 0")
            lines.append("  → 裁决: ____  关联/重复/暂缓  理由: ____")
        (B / ("review-RD-U%d.txt" % (i + 1))).write_text("\n".join(lines) + "\n",
                                                          encoding="utf-8", newline="\n")

    print("cards=%d applied_with_card=%d pending_unit=%d parts=%d" %
          (len(cards), len(applied), n, parts))
    print("by type:", dict(Counter(o["unit_type"] for o in out)))
    print("by km:", dict(Counter(o["km"] for o in out)))
    print("with card hits:", sum(1 for o in out if o["card_hits"]))
    print("with loc matches:", sum(1 for o in out if o["loc_matches"]))
    print("with resolved targets:", sum(1 for o in out if o["resolved_targets"]))
    print("strength3 loc (same loc+type):",
          sum(1 for o in out for h in o["loc_matches"] if h["strength"] == 3))


if __name__ == "__main__":
    main()
