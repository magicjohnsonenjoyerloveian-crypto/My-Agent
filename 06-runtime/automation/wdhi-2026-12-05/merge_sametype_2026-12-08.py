#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""合并同类型同名卡（2026-12-08 清单 119 组 / 130 张）。

用户指令：把这些相同的合并，合并时保留章节出处。

做法（每组合并到 keep 卡）：
  1. provenance：keep + 全部 drop 的条目逐条保留、按「部→章→行」排序（这是「保留章节出处」的主体）；
  2. label_alt：drop 的中文 label 记为「异名」，drop 的 label_alt 原样并入，全部去重；
  3. 其余标量字段 keep 优先，keep 缺失时用 drop 补；列表字段做并集；
  4. version 取组内最大 +1；
  5. summary/definition 保留 keep 原文（不动正文，避免破坏「依据：行 N」）；
  6. 删除 drop 卡文件；账本中指向 drop 的 target_ref 改指 keep，reason 追加合并说明，state 不变；
  7. 同步相关章的 manifest.output_hashes。

默认 dry-run，--apply 落盘。备份在 backup-merge-sametype-2026-12-08/。
"""
import argparse
import glob
import hashlib
import json
import os
import re
import shutil

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
KDIR = os.path.join(ROOT, "04-knowledge")
PLAN = os.path.join(HERE, "dup-merge-plan-2026-12-08.jsonl")
BACKUP = os.path.join(HERE, "backup-merge-sametype-2026-12-08")
DATE = "2026-12-08"

# 本轮补漏 18 组（keep, drops, 理由）；方向按通行译名校正
PATCH = [
    ("per-0396", ["per-1056"], "Thomas Bewick（1753—1828）木口木刻；「比威克」/「比维克」"),
    ("per-1498", ["per-0501"], "William Nicholson，「尼古尔森」/「尼科尔森」"),
    ("per-0502", ["per-1499"], "James Pryde，「普莱德」/「普瑞德」，Beggarstaffs 搭档"),
    ("per-1511", ["per-0548"], "Bruce Talbert，「塔伯特」/「塔尔伯特」"),
    ("per-0563", ["per-1390"], "Charles Rennie Mackintosh，「雷尼」/「伦尼」"),
    ("per-0607", ["per-1199"], "Hermann Muthesius，「穆特修斯」/「穆特休斯」"),
    ("per-1068", ["per-1493"], "Georges Braque，全名/短名"),
    ("per-1113", ["per-1185"], "Vladimir Mayakovsky，「马雅可夫斯基」/「马雅科夫斯基」"),
    ("per-1618", ["per-1120"], "Wyndham Lewis，全名/短名"),
    ("per-1126", ["per-1208"], "Richard Huelsenbeck，「胡森贝克」/「胡尔森贝克」"),
    ("per-1165", ["per-1931"], "James Montgomery Flagg，「弗拉格」/「弗莱格」"),
    ("per-1188", ["per-1217"], "Vladimir Tatlin，全名/短名"),
    ("per-1210", ["per-2075"], "John Heartfield，「哈特菲尔德」/「赫特菲尔德」"),
    ("per-1221", ["per-2230"], "Ilya Ehrenburg，「爱伦堡」/「埃伦堡」"),
    ("per-1235", ["per-2042"], "Joost Schmidt，「约斯特」/「乔斯特」"),
    ("ach-0041", ["ach-0108"], "Bloemenwerf（凡·德·维尔德自宅），「居住的房子」/「花场」"),
    ("per-1465", ["per-2078"], "Albert Renger-Patzsch，「伦格-帕契」/「伦杰·帕茨西」"),
    ("per-1471", ["per-2115"], "Leonetto Cappiello，「卡皮耶罗」/「卡皮罗」"),
]
FLIP = {"per-1621": ("per-2131", "Jan Le Witt 方向对调：保留通行译名「扬·莱维特」")}
ADD = {"per-1963": ("per-0723", "Kenneth Day 第四张写法「肯尼恩·戴」（full17 行596）")}


def card_paths():
    paths, types = {}, {}
    for p in glob.glob(os.path.join(KDIR, "*", "*.yaml")):
        p2 = p.replace("\\", "/")
        if p2.endswith("types.yaml") or "/quality/" in p2:
            continue
        c = yaml.safe_load(open(p, encoding="utf-8"))
        if isinstance(c, dict) and c.get("unit_id"):
            paths[c["unit_id"]] = p
            types[c["unit_id"]] = p2.split("/")[-2]
    return paths, types


def build_groups():
    groups = []
    for line in open(PLAN, encoding="utf-8"):
        if not line.strip():
            continue
        g = json.loads(line)
        groups.append({"keep": g["keep"], "drops": list(g["drops"]), "why": g["why"], "src": g["src"]})
    for k, ds, why in PATCH:
        groups.append({"keep": k, "drops": ds, "why": why, "src": ["本轮补漏"]})
    by_keep = {g["keep"]: g for g in groups}
    for old_keep, (new_keep, why) in FLIP.items():
        g = by_keep[old_keep]
        g["drops"] = [old_keep] + [d for d in g["drops"] if d != new_keep]
        g["keep"] = new_keep
        g["why"] += "；" + why
    for k, (extra, why) in ADD.items():
        by_keep[k]["drops"].append(extra)
        by_keep[k]["why"] += "；" + why
    return groups


II = "2026-margolin-world-design-history-ii"
_II_CACHE = None


def ii_index():
    global _II_CACHE
    if _II_CACHE is None:
        _II_CACHE = {}
        for f in glob.glob(os.path.join(ROOT, "02-sources", II, "*", "full*.md")):
            _II_CACHE[f] = open(f, encoding="utf-8").read().replace(" ", "")
    return _II_CACHE


def expand_citations(prov):
    """把第 ii 部主包 citation 展开为具体章路径（用 quote 前缀唯一定位）。"""
    idx = ii_index()
    ok = bad = 0
    for p in prov:
        if p.get("citation") != II:
            continue
        q = (p.get("quote") or "").replace(" ", "")[:24]
        if len(q) < 8:
            bad += 1
            continue
        hit = [f for f, t in idx.items() if q in t]
        if len(hit) == 1:
            p["citation"] = os.path.relpath(hit[0], ROOT).replace("\\", "/")
            ok += 1
        else:
            bad += 1
    return ok, bad


def pkey(p):
    c = p.get("citation") or ""
    part = 2 if "design-history-ii" in c else (1 if "design-history-i" in c else 3)
    m = re.search(r"第\s*(\d+)\s*章", c)
    ch = int(m.group(1)) if m else 0
    lm = re.search(r"行\s*(\d+)", p.get("locator") or "")
    ln = int(lm.group(1)) if lm else 0
    return (part, ch, ln)


def is_zh(s):
    return bool(re.search(r"[\u4e00-\u9fff]", s or ""))


def merge(keep_uid, drops, paths):
    k = yaml.safe_load(open(paths[keep_uid], encoding="utf-8"))
    ds = [yaml.safe_load(open(paths[u], encoding="utf-8")) for u in drops]

    alts = [dict(a) for a in (k.get("label_alt") or [])]
    seen = {a["value"] for a in alts} | {k["label"]}
    for d in ds:
        cand = [(d.get("label"), "zh" if is_zh(d.get("label")) else "en", "异名")]
        for a in d.get("label_alt") or []:
            cand.append((a.get("value"), a.get("script"), a.get("kind")))
        for v, sc, kd in cand:
            if v and v not in seen:
                alts.append({"value": v, "script": sc, "kind": kd})
                seen.add(v)

    prov = [dict(p) for p in (k.get("provenance") or [])]
    keys = {(p.get("citation"), p.get("locator"), (p.get("quote") or "")[:80]) for p in prov}
    for d in ds:
        for p in d.get("provenance") or []:
            key = (p.get("citation"), p.get("locator"), (p.get("quote") or "")[:80])
            if key not in keys:
                prov.append(dict(p))
                keys.add(key)
    expand_citations(prov)
    prov.sort(key=pkey)

    out = dict(k)
    out["label_alt"] = alts
    out["provenance"] = prov
    # 字段顺序：unit_id / label / label_alt / provenance 在前，其余沿用 keep 原序
    head = ["unit_id", "label", "label_alt", "provenance"]
    rest = [kk for kk in out if kk not in head]
    out = {kk: out[kk] for kk in [h for h in head if h in out] + rest}
    for d in ds:
        for key, val in d.items():
            if key in ("unit_id", "label", "label_alt", "provenance", "version", "evidence_status"):
                continue
            if key not in out or out[key] in (None, "", [], {}):
                out[key] = val
            elif isinstance(out[key], list) and isinstance(val, list):
                for it in val:
                    if it not in out[key]:
                        out[key].append(it)
    for key, val in k.items():
        if key not in out and key not in ("label_alt", "provenance"):
            out[key] = val
    vers = [k.get("version") or 1] + [d.get("version") or 1 for d in ds]
    out["version"] = max(vers) + 1
    return out


def dump(doc):
    return yaml.safe_dump(doc, allow_unicode=True, sort_keys=False,
                          default_flow_style=False, width=100000, indent=2)


def deep_replace(obj, mapping):
    """把值精确等于 drop uid 的字符串换成 keep uid；返回替换次数。"""
    n = 0
    if isinstance(obj, dict):
        for k in list(obj.keys()):
            v = obj[k]
            if isinstance(v, str) and v in mapping:
                obj[k] = mapping[v]; n += 1
            else:
                n += deep_replace(v, mapping)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            if isinstance(v, str) and v in mapping:
                obj[i] = mapping[v]; n += 1
            else:
                n += deep_replace(v, mapping)
    return n


def ledger_files():
    return sorted(glob.glob(os.path.join(ROOT, "03-processing", "*", "candidate-ledger.jsonl")))


def patch_ledgers(drop2keep, apply=False, uid_map=None):
    uid_map = uid_map or {}
    """把指向 drop 的 target_ref 改指 keep；返回每文件命中数。"""
    hit = {}
    for lp in ledger_files():
        pkg = os.path.basename(os.path.dirname(lp))
        out, n = [], 0
        raw = open(lp, encoding="utf-8").read()
        for line in raw.splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            tr = r.get("target_ref") or ""
            n0 = n
            n += deep_replace(r.get("payload") or {}, uid_map)
            for d, kp in drop2keep.items():
                if tr.endswith("/%s.yaml" % d):
                    r["target_ref"] = "04-knowledge/%s/%s.yaml" % (kp["type"], kp["keep"])
                    reason = (r.get("decision") or {}).get("reason") or ""
                    add = "；%s 合并：与 %s（%s）同为一实体，provenance 已并入，本卡撤回。" % (
                        DATE, kp["keep"], kp["keep_label"])
                    r.setdefault("decision", {})["reason"] = reason + add
                    r["updated_at"] = DATE
                    n += 1
                    break
            if n > n0 and not tr.endswith(tuple("/%s.yaml" % d for d in drop2keep)):
                reason = (r.get("decision") or {}).get("reason") or ""
                r.setdefault("decision", {})["reason"] = reason + "；%s 合并：所引用的重复卡已并入保留卡。" % DATE
                r["updated_at"] = DATE
            out.append(json.dumps(r, ensure_ascii=False))
        if n:
            hit[pkg] = n
            if apply:
                open(lp, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
                mpath = os.path.join(os.path.dirname(lp), "manifest.json")
                if os.path.exists(mpath):
                    m = json.load(open(mpath, encoding="utf-8"))
                    m.setdefault("output_hashes", {})["candidate-ledger.jsonl"] = (
                        "sha256:" + hashlib.sha256(open(lp, "rb").read()).hexdigest())
                    open(mpath, "w", encoding="utf-8", newline="\n").write(
                        json.dumps(m, ensure_ascii=False, indent=2) + "\n")
    return hit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--preview", type=int, default=0, help="打印前 N 组合并后的卡片")
    a = ap.parse_args()

    paths, types = card_paths()
    groups = build_groups()

    # 校验
    seen_keep, seen_drop = set(), set()
    errs = []
    for g in groups:
        k, ds = g["keep"], g["drops"]
        if k not in paths:
            errs.append("keep 不存在 " + k); continue
        if k in seen_keep:
            errs.append("keep 重复 " + k)
        seen_keep.add(k)
        for d in ds:
            if d in seen_drop:
                errs.append("drop 重复 " + d)
            seen_drop.add(d)
            if d in paths and types[d] != types[k]:
                errs.append("跨类型 %s(%s) -> %s(%s)" % (d, types[d], k, types[k]))
    errs = sorted(set(errs))
    if errs:
        print("校验失败：")
        for e in errs:
            print("  ", e)
        return 1
    if seen_keep & seen_drop:
        print("keep 与 drop 冲突：", sorted(seen_keep & seen_drop))
        return 1

    drop2keep = {}
    for g in groups:
        for d in g["drops"]:
            drop2keep[d] = {"keep": g["keep"], "type": types[g["keep"]],
                            "keep_label": yaml.safe_load(open(paths[g["keep"]], encoding="utf-8"))["label"]}

    # 幂等：已合并（version>=2）的 keep 不重写，避免 version 反复 +1
    done = set()
    for g in groups:
        if g["keep"] in paths:
            v = yaml.safe_load(open(paths[g["keep"]], encoding="utf-8")).get("version") or 1
            if v >= 2:
                done.add(g["keep"])
    docs = {g["keep"]: merge(g["keep"], g["drops"], paths)
            for g in groups if g["keep"] not in done and g["keep"] in paths}
    print("已合并跳过 %d 组，本次处理 %d 组" % (len(done), len(docs)))
    uid_map = {d: g["keep"] for g in groups for d in g["drops"]}
    ref_hits = []
    for u, pth in paths.items():
        if u in uid_map or u in docs:
            continue
        c = yaml.safe_load(open(pth, encoding="utf-8"))
        nref = deep_replace(c, uid_map)
        if nref:
            ref_hits.append((u, nref, c))
    n_drop = len(seen_drop)
    print("组 %d / 保留 %d / 撤回 %d（净减 %d → %d 卡）" % (
        len(groups), len(groups), n_drop, n_drop, len(paths) - n_drop))
    from collections import Counter
    print("类型分布", dict(Counter(types[g["keep"]] for g in groups)))
    print("账本改指预览：", patch_ledgers(drop2keep, apply=False, uid_map=uid_map))
    print("卡内悬空引用：", [(u, n) for u, n, _ in ref_hits])
    tot_prov = sum(len(v["provenance"]) for v in docs.values())
    multi = [(u, len(v["provenance"])) for u, v in docs.items() if len(v["provenance"]) >= 3]
    print("合并后 provenance 合计 %d 条；≥3 条出处的卡 %d 张" % (tot_prov, len(multi)))
    for u, n in sorted(multi, key=lambda x: -x[1])[:8]:
        print("   ", u, docs[u]["label"], n, "条")

    if a.preview:
        for g in groups[:a.preview]:
            print("\n===== " + g["keep"] + " ← " + "、".join(g["drops"]))
            print(dump(docs[g["keep"]]))

    if not a.apply:
        print("\n[dry-run] 未落盘")
        return 0

    # 备份
    os.makedirs(BACKUP, exist_ok=True)
    for u in list(seen_keep) + list(seen_drop) + [h[0] for h in ref_hits]:
        if u in paths and not os.path.exists(os.path.join(BACKUP, u + ".yaml")):
            shutil.copy2(paths[u], os.path.join(BACKUP, u + ".yaml"))
    for lp in ledger_files():
        pkg = os.path.basename(os.path.dirname(lp))
        if pkg in ("2026-margolin-world-design-history-i",) or "第2" in pkg:
            shutil.copy2(lp, os.path.join(BACKUP, pkg + "__ledger.jsonl"))
            mp = os.path.join(os.path.dirname(lp), "manifest.json")
            if os.path.exists(mp):
                shutil.copy2(mp, os.path.join(BACKUP, pkg + "__manifest.json"))

    # 写 keep、删 drop
    for u, doc in docs.items():
        deep_replace(doc, uid_map)
        open(paths[u], "w", encoding="utf-8", newline="\n").write(dump(doc))
    for u, nref, c in ref_hits:
        open(paths[u], "w", encoding="utf-8", newline="\n").write(dump(c))
    fail = []
    for d in sorted(seen_drop):
        if d in paths:
            try:
                os.remove(paths[d])
            except OSError as e:
                fail.append((d, str(e)))
    if fail:
        print("删除失败 %d 张：" % len(fail), fail[:5])

    hit = patch_ledgers(drop2keep, apply=True, uid_map=uid_map)
    print("\n已写入 %d 张保留卡，撤回 %d 张" % (len(docs), n_drop - len(done)))
    print("账本改指：", hit)
    print("备份：", BACKUP)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
