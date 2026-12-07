"""序列化 Agent 对 RC-3 / RC-4 / RC-5-evidence 的逐条语义裁决。

本脚本不做裁决：BH 集合（bibliographic_hint）是 Agent 通读 208 项 label +
statement 后逐条判定的结果，其余项判 source_claim。脚本只把判定序列化成
标准 overrides-RC-N.json，并做字段完整性预检（不写账本、不写知识卡）。

判定口径（与 AK-CE 的 20 条 lead 一致）：
  bibliographic_hint = 图版/转录/OCR/扉页/样张/图注/缺文/跨图续文/网站/
                       访问日期/书目/文献综述/引用边界 等「文献载体可读性」线索
  source_claim       = 源文对人物/机构/技术/事件/制度/作品/网络的陈述或论点，
                       及其年代/身份/数量疑点 等「源文命题内容」线索

全部为 undetermined evidence：按已授权方向逐条 km 复核改判 potential_duplicate
（与 RC-2 的 12 项同口径），旧 UNC 完整保留，复核依据写入 km.notes。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
B = ROOT / "06-runtime/automation/wdhi-2026-12-05"
PKG = ROOT / "03-processing/2026-margolin-world-design-history-i"

# Agent 逐条判定：bibliographic_hint 项（其余默认 source_claim）
BH = set("""
1404 1405 1427 1448 1491 1531 1559 1718 1719 1720 1735 1755 1759
1771 1788 1845 1921 1969 2035 3098
3449 3506 3773 3857 3995 4157
""".split())

KM_NOTE = ("旧 km=undetermined 系库仅 48–116 张卡时判定，已按当前全库 3423 卡"
           "重查重改判；非真重复，按路线 A 记为来源线索/核验留痕")

PARTS = [
    (3, "ids-RC-3.txt"),
    (4, "ids-RC-4.txt"),
    (5, "ids-RC-5-evidence.txt"),
]

rows = [json.loads(l) for l in (PKG / "candidate-ledger.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
byid = {r["candidate_id"]: r for r in rows}

for part, idfile in PARTS:
    ids = [l.strip() for l in (B / idfile).read_text(encoding="utf-8").splitlines() if l.strip()]
    ov = {}
    problems = []
    for cid in ids:
        r = byid[cid]
        pl = r.get("payload") or {}
        prov = pl.get("provenance") or []
        if not (pl.get("statement_zh") or "").strip():
            problems.append(cid + ": no statement_zh")
        if not any(p.get("quote") or p.get("paraphrase") for p in prov):
            problems.append(cid + ": no provenance quote/paraphrase")
        if r.get("candidate_type") != "evidence":
            problems.append(cid + ": not evidence")
        suf = cid.rsplit("-", 1)[-1]
        kind = "bibliographic_hint" if suf in BH else "source_claim"
        ov[cid] = {
            "decision": "applied_lead",
            "lead_kind": kind,
            "km_recheck": "potential_duplicate",
            "km_note": KM_NOTE,
            "note": ("文献载体/OCR/综述边界线索" if kind == "bibliographic_hint"
                     else "源文命题陈述及其疑点留痕，UNC 完整保留"),
        }
    if problems:
        raise SystemExit("preflight failed for part %d: %s" % (part, problems[:5]))
    out = B / ("overrides-RC-%d.json" % part)
    out.write_text(json.dumps(ov, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    bh = sum(1 for v in ov.values() if v["lead_kind"] == "bibliographic_hint")
    print("part %d: %d ids | BH=%d SC=%d | km_recheck=%d | preflight OK -> %s"
          % (part, len(ids), bh, len(ids) - bh, len(ids), out.name))
