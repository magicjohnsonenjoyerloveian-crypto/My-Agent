"""序列化 Agent 对 413 项 unit 的逐条语义裁决（RD 通道，2026-12-06）。

**脚本不做裁决**：ATTACH / DUP 两个集合是 Agent 逐条审阅
review-RD-compact-U1..U5.txt（413 行）+ review-RD-U1..U5.txt（4549 行）
+ 27 项 label 包含匹配逐条甄别 + 6 项 potential_duplicate 详情后给出的结论。
脚本只把结论序列化成 overrides-RD-U1..U5.json。

Agent 裁决口径（用户 2026-12-06 12:32 授权）：
  A applied_attach  关联既有卡（不新建 KU、不改 3423 卡与 graph）
  B duplicate_skipped 真重复
  E deferred        疑点暂缓

裁决依据：
 - 3 项 existing_target 的 target_refs 明确指向已 applied 且已落卡的候选，
   逐条核对 label 主干与源行，确认同一实体的不同写法 → applied_attach。
 - 6 项 potential_duplicate 逐条核对均不满足「label 相同 + 同一源行 + 同一实体」
   真重复判据（译本关系未核 / 同一器类的地域例证 / 不同阶段经营体 /
   类型候选不覆盖旧证据 / 源句缺文 / 题名与作者责任不同的疑同书误引）→ deferred。
 - 14 项 card 命中逐条甄别全是同名不同物或不同类型，且旧 km.notes 明确
   禁止合并（康斯坦丁大帝、18 世纪卡斯隆、1453 征服者穆罕默德二世、
   设计文化 term vs publication、皮尔斯肥皂广告 work vs institution 等）→ deferred。
 - 其余 390 项均为编者概括名 / 书目读法候选，UNC 明确「正式名称待核 /
   译名待核 / 版本未定 / 身份待消歧 / 禁止直接写回」，且 label 规范化
   对 3386 项已 applied 候选回查 372 项零命中 → deferred。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
B = ROOT / "06-runtime/automation/wdhi-2026-12-05"

# Agent 逐条确认：同一实体的不同写法，target 为既有卡（不新建、不修改卡片）
ATTACH = {
    "cand-wdhi-4707": "04-knowledge/institutions/ins-0133.yaml",  # 维克斯父子公司 -> 维克斯公司（Vickers）
    "cand-wdhi-4708": "04-knowledge/terms/trm-0524.yaml",          # 马克沁机枪 -> 马克沁机枪（历史设计）
    "cand-wdhi-4711": "04-knowledge/institutions/ins-0132.yaml",  # 克虏伯公司 -> 克虏伯公司（Krupp）
}

# Agent 逐条确认：6 项 potential_duplicate 均非真重复 -> 空集
DUP = set()

TODAY = "2026-12-06"


def main() -> None:
    items = [json.loads(l) for l in (B / "proposal-unit-recheck.jsonl")
             .read_text(encoding="utf-8").splitlines() if l.strip()]
    by_id = {o["candidate_id"]: o for o in items}
    assert len(items) == 413, len(items)
    assert set(ATTACH) <= set(by_id), "ATTACH id not in pending unit"
    assert set(DUP) <= set(by_id), "DUP id not in pending unit"

    all_ov = {}
    for cid, o in by_id.items():
        label = o["label"]
        unc = (o["uncertainty"][0] if o["uncertainty"] else "源文未给专名或完整书目")
        loc_n = len(o["loc_matches"])
        top = o["loc_matches"][0]["target"] if o["loc_matches"] else None
        if cid in ATTACH:
            t = ATTACH[cid]
            ref = (o["resolved_targets"][0]["ref"] if o["resolved_targets"] else "?")
            note = ("RD 复核(%s)：km=existing_target，target_refs 指向已 applied 候选 %s；"
                    "逐条核对 label 主干「%s」与源行，确认为同一实体的不同写法 -> "
                    "applied_attach 关联既有卡 %s，不新建 KU、不修改卡片、不改 graph。" %
                    (TODAY, ref, label, t))
            all_ov[cid] = {"decision": "applied_attach", "target": t, "note": note}
        elif cid in DUP:
            note = ("RD 复核(%s)：真重复（label 相同 + 同一源行 + 同一实体）-> duplicate_skipped。" % TODAY)
            all_ov[cid] = {"decision": "duplicate_skipped", "note": note}
        else:
            note = ("RD 复核(%s)：「%s」为编者概括名/书目读法候选；%s。"
                    "按用户 %s 口径（只关联既有卡/判重复/疑点暂缓，不新建 KU、"
                    "不改 3423 卡与 graph）判 deferred；旧 km.notes/UNC 保留。" %
                    (TODAY, label, unc[:110], TODAY))
            if loc_n:
                note += (" 同/近源行已有 %d 项 applied 候选覆盖（如 %s），"
                         "后续可回源核译名再判。" % (loc_n, top))
            else:
                note += " 全库重查重零命中，未发现可关联的既有卡。"
            all_ov[cid] = {"decision": "deferred", "note": note}

    # 按 5 批切片（与 ids-RD-U<N>.txt 一致）
    for part in range(1, 6):
        ids = [l.strip() for l in (B / ("ids-RD-U%d.txt" % part))
               .read_text(encoding="utf-8").splitlines() if l.strip()]
        chunk = {cid: all_ov[cid] for cid in ids}
        (B / ("overrides-RD-U%d.json" % part)).write_text(
            json.dumps(chunk, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8", newline="\n")
        from collections import Counter
        print("U%d: %d ids | %s | preflight %s" %
              (part, len(ids), dict(Counter(v["decision"] for v in chunk.values())),
               "OK" if set(ids) <= set(all_ov) else "FAIL"))

    from collections import Counter
    print("TOTAL:", dict(Counter(v["decision"] for v in all_ov.values())))


if __name__ == "__main__":
    main()
