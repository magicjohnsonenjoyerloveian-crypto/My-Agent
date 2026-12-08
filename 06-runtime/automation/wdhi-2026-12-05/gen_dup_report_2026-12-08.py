#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""同名复查报告生成（2026-12-08）。只读：不合并、不改卡。

输入：
  - 全库卡片（label / label_alt / unit_type / provenance）
  - 旧合并清单 dedup-A-D-2026-12-07.md（79 组 84 卡，已回滚，仍待执行）
  - 本轮扫描 dup-scan-groups.jsonl + 逐组人工定性结果（下方常量）
输出：
  dup-scan-2026-12-08.md   供人读
  dup-merge-plan-2026-12-08.jsonl  机器可执行清单（keep → drops）
"""
import glob
import json
import os
import re
from collections import Counter

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.dirname(os.path.abspath(__file__))

# ---- 本轮新增：同一实体（保留 → 撤回） ----
NEW = [
    # 人物
    ("per-1330", ["per-2237"], "Kurt Tucholsky", "person", "同一作家；第24章行442与第25章行640各建一卡，同名同外文名"),
    ("per-1125", ["per-2243"], "Marcel Janco", "person", "简科/詹科，同一达达发起人（1895—1985）"),
    ("per-1822", ["per-2044"], "Paul Jaray", "person", "亚雷/杰瑞，同一匈牙利流线型工程师（1889—1974）"),
    ("per-1262", ["per-2079"], "Walter Peterhans", "person", "佩德汉斯/比特汉斯，同一包豪斯摄影教师"),
    ("per-1657", ["per-2258"], "Tim Benton", "person", "本顿/本登，同一建筑史学者；第22章与第25章重复"),
    ("per-1656", ["per-2257"], "Charlotte Benton", "person", "本顿/本登，同上；合编者"),
    ("per-1621", ["per-2131"], "Jan Le Witt", "person", "乐·维特/莱维特（Le Witt / Lewitt），同一波兰裔英国设计师（1907—1991）"),
    ("per-0697", ["per-2193"], "Kálmán Kandó", "person", "坎多/康多，同一匈牙利电气铁路工程师（1869—1931）"),
    ("per-1014", ["per-1332"], "Walter Tiemann", "person", "蒂曼，同一莱比锡字体设计师（1876—1951）"),
    ("per-1276", ["per-0878"], "Catherine Beecher", "person", "比切/比彻/毕秋三张卡，同一美国人；保留标准译名「比彻」，另两张并入（毕秋由旧清单处理）"),
    ("per-1697", ["per-2207"], "Benito Mussolini", "person", "墨索里尼，同一人；第21章全名卡与第25章简称卡"),
    ("per-0739", ["per-1200", "per-2090"], "Henry van de Velde", "person", "维尔德/威尔德/范·德费尔·德三张卡，同一人（1863—1957）；per-2090 为 OCR 破名"),
    ("per-0798", ["per-1765"], "Richard Roland Holst", "person", "霍斯特/霍尔斯特，同一荷兰画家（1868—1938）"),
    ("per-0806", ["per-1766"], "Chris Lebeau", "person", "科里斯·勒博/克里斯·勒博，同一荷兰设计师（1878—1945）"),
    ("per-0238", ["per-1308"], "Paul Renner", "person", "瑞纳/伦纳，同一德国字体设计师（Futura）"),
    ("per-0078", ["per-2089"], "David Crowley", "person", "克罗利/克劳利，同一设计史学者"),
    ("per-0494", ["per-0590"], "William Pickering", "person", "皮克林，同一19世纪英国出版商（1796—1854）"),
    ("per-1998", ["per-2001"], "Josef Gočár", "person", "戈恰尔/卡恰尔，同一捷克建筑师（1880—1945）；1925 巴黎博览会捷克馆"),
    # 机构
    ("ins-0461", ["ins-0792"], "Venesta", "institution", "同一胶合板公司；英文名与音译各建一卡"),
    ("ins-0598", ["ins-0689"], "wohnbedarf", "institution", "同一苏黎世公司；意译「住宅需求」与音译「沃恩贝达夫」各建一卡"),
    # 著作
    ("wrk-1164", ["wrk-1466"], "L'Esprit Nouveau", "work", "同一杂志；第21章行67与第25章行58重复"),
    ("wrk-1074", ["wrk-1496"], "Typographische Mitteilungen", "work", "同一德国期刊；中文一名「印刷信息」、一名「版式设计中的交流」"),
    ("wrk-1416", ["wrk-1585"], "Art Deco 1910—1939", "work", "同一文集；两章各建一卡，题名 OCR 作「装饰艺术品」"),
    ("wrk-1621", ["wrk-1622"], "Viennese Design and the Wiener Werkstätte", "work", "同一本书；两卡同引第25章行692，其中一张题名误作《达戈波特·比奇…》"),
]

# ---- 旧清单已列，但当时漏掉的第三张卡 ----
EXTRA = [
    ("per-1009", ["per-1211"], "Ludwig Hohlwein", "person", "旧清单只并 per-1174；per-1211「霍尔韦恩」为第三张"),
    ("per-1378", ["per-2008"], "Amédée Ozenfant", "person", "旧清单只并 per-1854；per-2008「奥则范特」为第三张"),
    ("per-1658", ["per-2259"], "Ghislaine Wood", "person", "旧清单只并 per-1962；per-2259「吉斯兰·伍德」为第三张"),
]

# ---- 同名不同人：不合并，建议消歧 ----
SAME_NAME_DIFF_PERSON = [
    ("威廉·莫里斯", ["per-0052", "per-1581"], "工艺美术运动莫里斯 vs 汽车企业家 William Morris（Lord Nuffield，1877—1963）"),
    ("弗朗西斯·培根", ["per-0179", "per-1560"], "哲学家（1561—1626）vs 画家（1909—1992）"),
    ("约翰·贝尔", ["per-0395", "per-0484"], "印刷商 John Bell（1745—1831）vs 学院派画家 John Bell"),
    ("雷内·朱伯特", ["per-1344", "per-1464"], "D.I.M. 总监（？—1931）vs 摄影家 René Zuber（1902—1979）"),
    ("乔治·瓦利斯", ["per-0848", "per-0850"], "艺术学校校长 George Wallis vs 蒸汽机设计者 George Corliss（L2 机械命中）"),
    ("安娜·西蒙斯", ["per-0604", "per-2238"], "Anna Simons（1871—1951）vs 作家 Anna Seghers"),
    ("康斯坦丁", ["per-0110", "per-1641"], "罗马皇帝 vs 英国历史学者 Stephen Constantine"),
    ("威廉·佩蒂", ["per-0183", "per-0460"], "William Petty（1623—1687）vs 木刻活字设计师 William Page（1829—1906）"),
    ("那卡斯·奥斯曼", ["per-0295", "per-0633"], "16世纪奥斯曼宫廷画师 vs 巴黎改造者奥斯曼男爵（1809—1891）"),
    ("乔治·杰克", ["per-0539", "per-0762"], "Morris 商行家具设计师 George Jack（1855—1932）vs 丹麦银匠 Georg Jensen（1866—1935）"),
    ("保罗·德尔梅", ["per-1379", "per-1800"], "Paul Dermée vs 画家 Paul Delvaux"),
    ("安德烈·布莱顿", ["per-1382", "per-1407"], "André Breton vs Jules-Louis Breton（法国发明办公室创建者）"),
    ("尼古拉斯", ["per-1819", "per-1944"], "Nicolas Vadasz vs Maria Nicholas（L2 机械命中）"),
]

# ---- 同名不同物：不合并，建议消歧 ----
SAME_NAME_DIFF_OBJECT = [
    ("格拉斯哥艺术学院", ["ach-0045", "ins-0178"], "校舍建筑 vs 办学机构"),
    ("米兰三年展", ["evt-0099", "evt-0109"], "1936 届 vs 1933 届，同一系列不同届次"),
    ("大西部铁路公司", ["ins-0233", "ins-0494"], "加拿大 GWR vs 英国 GWR"),
    ("工业艺术协会", ["ins-0442", "ins-0544"], "英国 SIA vs 荷兰 BKI"),
    ("笛卡尔", ["ins-0703", "per-1129"], "荷兰公司 Decart vs 哲学家"),
    ("伏尔泰酒馆", ["ins-0310", "wrk-0780"], "场所 vs 同名刊物"),
    ("克里斯托弗·德雷瑟", ["per-0053", "wrk-0211"], "人 vs 同名专著"),
    ("乔叟", ["per-0261", "trm-0398"], "诗人 vs 莫里斯字体名"),
    ("君士坦丁堡", ["plc-0038", "wrk-1014"], "城市 vs 卡门斯基诗作"),
    ("工业设计", ["trm-0062", "wrk-0028"], "概念 vs Heskett 专著"),
    ("工业设计史", ["wrk-0013", "wrk-1275"], "何人可教材 vs 1919—1990 文集"),
    ("排版指南", ["wrk-0158", "wrk-0159"], "Fournier 1764 vs Bodoni 1818，源文明确「相呼应」"),
    ("堂·吉诃德", ["wrk-0319", "wrk-0895"], "1836 插图版 vs 石版海报"),
    ("《工作》", ["wrk-1386", "wrk-1412", "wrk-1559"], "瑞士 Das Werk / 希腊 Erga / 匈牙利 Munka"),
    ("《生活》", ["wrk-1116", "wrk-1465"], "美国 Life vs 捷克 Život"),
    ("《广告》", ["wrk-1520", "wrk-1566"], "捷克 KAGR 的 Reklama vs 克罗地亚 Reklama"),
    ("风格派 / 《风格》", ["trm-0602", "wrk-1065", "wrk-1197"], "运动 vs 杂志 vs 奥弗里专著《风格派》"),
    ("顶点团体 / 《顶点》", ["ins-0785", "wrk-1567"], "诗人团体 vs 同名刊物"),
    ("查尔斯·W.霍布森", ["ins-0511", "per-1606"], "曼彻斯特经销处 vs 广告主本人"),
]

# ---- 待核，不动 ----
PENDING = [
    ("安布罗斯·希尔 / Ambrose Heal", ["per-0571", "per-1530"], "per-1530 明写 Ambrose Heal；per-0571 源行被版面截断、无外文名，不能断言同人"),
    ("未来体 / 富图拉字体", ["trm-0609", "wrk-1359"], "同一字体，术语卡与作品卡跨类型，是否合并需先定契约"),
    ("Royal Academy", ["ins-0095", "ins-0459"], "「皇家学院」与「皇家艺术研究院」需核外文名与成立背景"),
    ("Siemens", ["ins-0131", "ins-0345"], "Siemens & Halske 与西门子公司，法人延续关系未定"),
    ("Mir Iskusstva", ["ins-0188", "wrk-0381"], "团体与同名杂志的关系待核"),
    ("Beggarstaff Brothers", ["ins-0096", "per-1497"], "机构卡与组合人名卡，可能同一对象的两种记法"),
]


def load_cards():
    idx = {}
    for p in glob.glob(os.path.join(ROOT, "04-knowledge", "*", "*.yaml")):
        p2 = p.replace("\\", "/")
        if p2.endswith("types.yaml") or "/quality/" in p2:
            continue
        c = yaml.safe_load(open(p, encoding="utf-8"))
        if isinstance(c, dict) and c.get("unit_id"):
            idx[c["unit_id"]] = c
    return idx


def old_plan():
    p = os.path.join(OUT, "dedup-A-D-2026-12-07.md")
    rows = []
    for line in open(p, encoding="utf-8"):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 8 or not re.match(r"^\d+$", cells[0]):
            continue
        keep = re.sub(r"[`\s]", "", cells[4])
        drop = re.sub(r"[`\s]", "", cells[6])
        if keep.startswith(("per-", "ins-", "wrk-", "trm-", "ach-")):
            rows.append({"keep": keep, "drop": drop, "label": cells[2], "note": cells[7]})
    return rows


def main():
    cards = load_cards()
    old = old_plan()
    missing = [r for r in old if r["keep"] not in cards or r["drop"] not in cards]
    done = [r for r in missing if "尔特" in r["label"]]
    old = [r for r in old if r not in missing]
    print("卡数", len(cards), "| 旧清单剩余", len(old), "张，已执行", len(missing), "张（%s）" % "、".join(r["label"] for r in missing))

    plan, problems = [], []
    for keep, drops, ext, typ, why in NEW + EXTRA:
        for d in drops:
            if keep not in cards or d not in cards:
                problems.append((keep, d))
        plan.append({"keep": keep, "drops": drops, "ext": ext, "type": typ, "why": why,
                     "src": "本轮新增" if (keep, drops, ext, typ, why) in NEW else "旧组补漏"})
    for r in old:
        plan.append({"keep": r["keep"], "drops": [r["drop"]], "ext": "", "type": "",
                     "why": r["note"], "src": "旧清单"})

    if problems:
        raise SystemExit("uid 缺失：%s" % problems)

    # 同一保留卡的多组（旧清单 + 补漏/新增）合并为一组
    coal = {}
    for g in plan:
        c = coal.setdefault(g["keep"], {"keep": g["keep"], "drops": [], "ext": [], "why": [], "src": []})
        c["drops"] += [d for d in g["drops"] if d not in c["drops"]]
        c["why"].append(g["why"])
        c["ext"].append(g["ext"])
        c["src"].append(g["src"])
    groups = list(coal.values())

    drop_uids = [d for g in groups for d in g["drops"]]
    dup = [k for k, v in Counter(drop_uids).items() if v > 1]
    if dup:
        raise SystemExit("同一卡被重复撤回：%s" % dup)
    for g in groups:
        assert g["keep"] not in drop_uids, g

    with open(os.path.join(OUT, "dup-merge-plan-2026-12-08.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for g in groups:
            g2 = dict(g)
            g2["keep_label"] = cards[g["keep"]]["label"]
            g2["drop_labels"] = [cards[d]["label"] for d in g["drops"]]
            g2["why"] = "；".join(w for w in g["why"] if w)
            f.write(json.dumps(g2, ensure_ascii=False) + "\n")

    def lab(u):
        return f"`{u}` {cards[u]['label']}"

    new_p = [g for g in plan if g["type"] == "person" and g["src"] == "本轮新增"]
    new_i = [g for g in plan if g["type"] == "institution"]
    new_w = [g for g in plan if g["type"] == "work"]
    extra = [g for g in plan if g["src"] == "旧组补漏"]
    oldp = [g for g in plan if g["src"] == "旧清单"]

    L = []
    L.append("# 全库同名重复复查（2026-12-08）\n")
    L.append(f"范围：`04-knowledge/` 全部 **{len(cards)}** 张卡（13 类，不含 `_quarantine`）。只读复查，未合并、未改卡。\n")
    L.append("线索：① 同 `label` 精确聚类 **61 组**；② 同类型近同名（后缀扩展 / 编辑距离 1）**77 组**；"
             "③ `label_alt` 外文名归一化同值 **65 组**。三条线索合并去重后逐组读卡定性。\n")
    L.append("## 一、结论\n")
    L.append("| 类别 | 组数 | 撤回卡 | 处置 |")
    L.append("|---|---|---|---|")
    n_old_keep = len({r["keep"] for r in old})
    L.append(f"| 真重复·旧清单（2026-12-07 已列，回滚后未执行） | {n_old_keep} | {len(old)} | 待授权合并 |")
    L.append(f"| 真重复·本轮新增 | {len(new_p)+len(new_i)+len(new_w)} | {sum(len(g['drops']) for g in new_p+new_i+new_w)} | 待授权合并 |")
    L.append(f"| 真重复·旧组补漏（第三张卡） | {len(extra)} | {len(extra)} | 待授权合并 |")
    L.append(f"| **合并合计** | **{len(groups)}** | **{len(drop_uids)}** | 库 {len(cards)} → **{len(cards)-len(drop_uids)}** |")
    L.append(f"| 同名不同人 | {len(SAME_NAME_DIFF_PERSON)} | 0 | 不合并，建议 label 消歧 |")
    L.append(f"| 同名不同物 | {len(SAME_NAME_DIFF_OBJECT)} | 0 | 不合并，建议 label 消歧 |")
    L.append(f"| 待核 | {len(PENDING)} | 0 | 暂不动 |")
    L.append("")
    L.append("> 合计按「保留卡」去重：旧清单里有 5 张保留卡各带 2 张撤回卡，故 78+24+3 行并成 101 组。")
    L.append("")

    L.append("## 二、本轮新增：同一实体（人物）\n")
    L.append("| # | 保留 | 撤回 | 外文名 | 判据 |")
    L.append("|---|---|---|---|---|")
    for i, g in enumerate(new_p, 1):
        L.append(f"| {i} | {lab(g['keep'])} | {'、'.join(lab(d) for d in g['drops'])} | {g['ext']} | {g['why']} |")
    L.append("")
    L.append("## 三、本轮新增：机构与著作\n")
    L.append("| # | 保留 | 撤回 | 外文名 | 判据 |")
    L.append("|---|---|---|---|---|")
    for i, g in enumerate(new_i + new_w, 1):
        L.append(f"| {i} | {lab(g['keep'])} | {'、'.join(lab(d) for d in g['drops'])} | {g['ext']} | {g['why']} |")
    L.append("")
    L.append("## 四、旧组补漏：同一实体第三张卡\n")
    L.append("| 保留 | 追加撤回 | 外文名 | 说明 |")
    L.append("|---|---|---|---|")
    for g in extra:
        L.append(f"| {lab(g['keep'])} | {'、'.join(lab(d) for d in g['drops'])} | {g['ext']} | {g['why']} |")
    L.append("")
    L.append("## 五、同名不同人（不合并）\n")
    L.append("| 同名 | 卡 | 区分 |")
    L.append("|---|---|---|")
    for name, uids, why in SAME_NAME_DIFF_PERSON:
        L.append(f"| {name} | {'、'.join(lab(u) for u in uids)} | {why} |")
    L.append("")
    L.append("## 六、同名不同物（不合并）\n")
    L.append("| 同名 | 卡 | 区分 |")
    L.append("|---|---|---|")
    for name, uids, why in SAME_NAME_DIFF_OBJECT:
        L.append(f"| {name} | {'、'.join(lab(u) for u in uids)} | {why} |")
    L.append("")
    L.append("## 七、待核（暂不动）\n")
    L.append("| 对象 | 卡 | 未决原因 |")
    L.append("|---|---|---|")
    for name, uids, why in PENDING:
        L.append(f"| {name} | {'、'.join(lab(u) for u in uids)} | {why} |")
    L.append("")
    L.append(f"## 八、旧清单（剩余 {len(old)} 张）\n")
    L.append("沿用 `dedup-A-D-2026-12-07.md`（A 类 40 组 + D 类 39 组，共 84 卡）。其中「汉斯·鲁迪·尔特 / 埃尔特」一组 2 张"
             "已于 2026-12-07 单独合并（`04-knowledge/migrations/2026-12-07-merge-erdt.md`），其余 83 张 uid 全部仍在库。"
             "该清单 2026-12-07 曾执行后回滚，卡片与账本已回到合并前状态。\n")
    L.append("## 九、根因与建议\n")
    L.append("1. 同一实体在不同章反复出场，每章只对本批新卡查重，跨章漏网；译名一变（简科/詹科、亚雷/杰瑞）即无法命中。")
    L.append("2. 第 21—25 章新增卡里，仍有一批「同名同外文名」的整卡重复（图霍夫斯基、本顿父子、蒂曼等），说明按章查重只查了 label 精确值。")
    L.append("3. 建议合并分两步：先做本轮新增 24 组（25 卡）+ 补漏 3 张，共 28 卡；再做旧清单 83 张。每步单独备份、单独验收。")
    L.append(f"4. 同名不同人/物的 {len(SAME_NAME_DIFF_PERSON)+len(SAME_NAME_DIFF_OBJECT)} 组建议只改 label 消歧（加限定词），不动卡数与 provenance。")
    L.append("")
    open(os.path.join(OUT, "dup-scan-2026-12-08.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L))

    print("plan groups", len(groups), "drops", len(drop_uids), "→", len(cards) - len(drop_uids))
    print("新增", len(new_p) + len(new_i) + len(new_w), "补漏", len(extra), "旧", len(oldp))
    print("report →", os.path.join(OUT, "dup-scan-2026-12-08.md"))


if __name__ == "__main__":
    main()
