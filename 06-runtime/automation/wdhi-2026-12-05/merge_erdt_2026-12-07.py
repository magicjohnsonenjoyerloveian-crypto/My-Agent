#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""合并 Hans Rudi Erdt（1881—1918）三张同名卡。

per-1006 / per-1171 的 label 为「汉斯·鲁迪·尔特」（源文 OCR 掉「埃」），
per-1249 为「汉斯·鲁迪·埃尔特」并带 label_alt Hans Rudi Erdt。
用户 2026-12-07 指出三者实为同一人，应合并。

做法：
  1. 保留 per-1249（label 正确、有外文名）；provenance 并入另两张卡的全部条目；
  2. 追加 label_alt「汉斯·鲁迪·尔特」（异写，保证旧检索仍命中）；
  3. 撤回 per-1006 / per-1171 两张卡文件（备份见 backup-merge-erdt-2026-12-07）；
  4. 第1部账本两条 applied 候选的 target_ref 改指 per-1249，decision.reason 追加合并说明。
     候选状态保持 applied：其内容确实写进了 per-1249，不是 skipped。

默认 dry-run；--apply 才落盘。
"""
import argparse
import json
import os
import shutil
import sys

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PERSONS = os.path.join(ROOT, "04-knowledge", "persons")
KEEP = "per-1249"
DROPS = ["per-1006", "per-1171"]
LEDGER = os.path.join(ROOT, "03-processing",
                      "2026-margolin-world-design-history-i",
                      "candidate-ledger.jsonl")
CAND_IDS = {"cand-wdhi-4233", "cand-wdhi-4791"}
CH21 = "02-sources/2026-margolin-world-design-history-ii/第21章魏玛德国/full21.md"

SUMMARY = ("德国海报设计师（1881—1918）。来柏林前在慕尼黑学习实用艺术，"
           "后为柏林「海报风」艺术家，属「适当的海报派」；受欧宝委托设计海报；"
           "一战期间为德国宣传海报主要设计师之一，绘有 U 艇船长透过潜望镜凝视等。"
           " 依据：行 204")


def load(uid):
    with open(os.path.join(PERSONS, uid + ".yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


def q(s):
    return json.dumps(s, ensure_ascii=False)


def build_card():
    keep = load(KEEP)
    drops = [load(u) for u in DROPS]

    prov = []
    for p in keep["provenance"]:
        p = dict(p)
        if p["citation"] == "2026-margolin-world-design-history-ii":
            p["citation"] = CH21
        prov.append(p)
    for c in drops:
        for p in c.get("provenance") or []:
            p = dict(p)
            if p["citation"] == "2026-margolin-world-design-history-ii":
                p["citation"] = CH21
            prov.append(p)
    # 按章序整理：第17章 → 第19章 → 第21章
    order = {"第17章": 0, "第19章": 1, "第21章": 2}
    prov.sort(key=lambda p: (order.get(p["citation"].split("/")[-2][:4], 9),
                             int(p["locator"].split()[-1])))

    alts = [dict(a) for a in keep.get("label_alt") or []]
    seen = {a["value"] for a in alts}
    for a in drops:
        for alt in a.get("label_alt") or []:
            if alt["value"] not in seen:
                alts.append(dict(alt))
                seen.add(alt["value"])
    if "汉斯·鲁迪·尔特" not in seen:
        alts.append({"value": "汉斯·鲁迪·尔特", "script": "zh", "kind": "异写"})

    lines = ["unit_id: " + q(KEEP), "label: " + q(keep["label"]), "label_alt:"]
    for a in alts:
        lines.append("  - value: " + q(a["value"]))
        lines.append("    script: " + q(a["script"]))
        lines.append("    kind: " + q(a["kind"]))
    lines.append("provenance:")
    for p in prov:
        lines.append("  - citation: " + q(p["citation"]))
        lines.append("    locator: " + q(p["locator"]))
        lines.append("    quote: " + (q(p["quote"]) if p.get("quote") else "null"))
        lines.append("    paraphrase: " + (q(p["paraphrase"]) if p.get("paraphrase") else "null"))
    lines += ["summary: " + q(SUMMARY), "version: 2", "evidence_status: 二次", ""]
    return "\n".join(lines), prov, alts


def patch_ledger(text):
    out, hit = [], []
    for line in text.splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get("candidate_id") in CAND_IDS:
            hit.append(r["candidate_id"])
            r["target_ref"] = "04-knowledge/persons/%s.yaml" % KEEP
            reason = (r.get("decision") or {}).get("reason") or ""
            add = ("；2026-12-07 合并：与 %s 同为人 Hans Rudi Erdt（1881—1918），"
                   "provenance 已并入 %s，本卡撤回。" % ("per-1249", KEEP))
            r.setdefault("decision", {})["reason"] = reason + add
            r["updated_at"] = "2026-12-07"
            line = json.dumps(r, ensure_ascii=False)
        out.append(line)
    return "\n".join(out) + "\n", hit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    text, prov, alts = build_card()
    with open(LEDGER, encoding="utf-8") as f:
        ledger_new, hit = patch_ledger(f.read())

    print("keep:", KEEP, "| provenance 条目", len(prov), "| label_alt", [x["value"] for x in alts])
    print("drop:", DROPS, "| 账本命中", hit)
    print("summary 长度（不含依据后缀）", len(SUMMARY.split(" 依据")[0]))
    if not a.apply:
        print("\n--- dry-run，以下为 per-1249 新内容 ---\n")
        print(text)
        return
    if set(hit) != CAND_IDS:
        sys.exit("账本未命中全部候选，停止")

    with open(os.path.join(PERSONS, KEEP + ".yaml"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    for u in DROPS:
        os.remove(os.path.join(PERSONS, u + ".yaml"))
    with open(LEDGER, "w", encoding="utf-8", newline="\n") as f:
        f.write(ledger_new)
    print("APPLIED: per-1249 重写，per-1006 / per-1171 已撤回，账本 2 条改指")


if __name__ == "__main__":
    main()
