#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""力导向知识图谱构建器（04-knowledge → 单页可交互 HTML）。

与 scripts/build_graph.py 的区别
--------------------------------
build_graph.py 只画卡内显式 *_ref 字段，当前全库仅 7 条边，
1593 张卡会摊成一张没有结构的散点图。
本脚本额外抽取一类**可核查的边**：

    co（证据共现）—— A 卡自己的 provenance.quote / paraphrase / summary
    原文里出现了 B 卡的 label 或 label_alt。边权 = 出现该名字的证据条数。
    它不推断语义谓词，只陈述「A 的证据原文提到了 B」这一事实，
    因此在「状态诚实」上仍然站得住：任何一条 co 边都能回到 A 卡原文核对。

边类型
------
    ref  卡片字段明示的关系（related_unit_refs / participants / *_ref(s)）
    co   证据原文共现（同名最长匹配，双向去重）
    dup  两张卡 label 完全相同（重复摄入线索，非语义关系）

产物
----
    05-outputs/graph/force/index.html      自包含单页（内嵌快照，可离线双击打开）
    05-outputs/graph/force/graph-data.json 最新图数据（供页面轮询热更新）
    05-outputs/graph/force/graph-data.js   同上，file:// 协议下的兜底载体

用法
----
    python scripts/build_force_graph.py                # 构建一次
    python scripts/build_force_graph.py --watch        # 监控 04-knowledge，变化即重建
    python scripts/build_force_graph.py --serve        # 构建 + 起本地 http（页面自动热更新）
    python scripts/build_force_graph.py --watch --serve
"""

import argparse
import collections
import glob
import hashlib
import json
import os
import re
import sys
import time

try:
    import yaml
except ImportError:
    sys.exit("缺少 pyyaml：pip install pyyaml")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWLEDGE = os.path.join(ROOT, "04-knowledge")
SOURCES = os.path.join(ROOT, "02-sources")
TYPES_FILE = os.path.join(KNOWLEDGE, "types.yaml")
TEMPLATE = os.path.join(ROOT, "scripts", "kg_template.html")
DEFAULT_OUT = os.path.join(ROOT, "05-outputs", "graph", "force")

SKIP_DIRS = {"audit", "migrations", "other-pool", "_quarantine", "structure", "quality"}
SKIP_KEYS = {"evidence_ref", "evidence_refs", "derived_from", "provenance", "unit_id"}

# 13 类类型的配色（深色底上的高饱和暖冷对比）
TYPE_COLORS = {
    "civilization": "#a78bfa",
    "family": "#f472b6",
    "person": "#ff8a5c",
    "institution": "#c084fc",
    "polity": "#f87171",
    "place": "#4ade80",
    "architecture": "#38bdf8",
    "archive": "#94a3b8",
    "work": "#fbbf24",
    "publication": "#e879f9",
    "term": "#5eead4",
    "procedure": "#60a5fa",
    "event": "#fb7185",
}
TYPE_LABELS = {
    "civilization": "文明", "family": "家族", "person": "人物",
    "institution": "机构", "polity": "政体", "place": "地点",
    "architecture": "建筑", "archive": "档案", "work": "作品",
    "publication": "出版物", "term": "术语", "procedure": "流程",
    "event": "事件",
}

CH_RE = re.compile(r"第\s*(\d+)\s*章\s*([^/\\]*)")
CHAPTER_ORDER = ["总论", "序言", "导论", "附记"]

# 来源文件没有章标题（只叫 full1 / full2 …）时，补上正式章名。
# 后续若这些来源拆出带「第N章」的目录，这里的条目会自动失效，不用再维护。
CHAPTER_ALIAS = {
    "全文 1": "第1章 史前时代",
    "全文 2": "第2章 早期文明",
    "全文 3": "第3章 古典时期和早期拜占庭",
}

# 来源目录里不属于正文分章的文件夹
SOURCE_ROOT_CHAPTERS = {
    "导论": "导论",
    "目录": "目录",
    "参考文献": "参考文献",
    "参考书目": "参考文献",
}


# ---------------------------------------------------------------- 基础读取

def load_prefixes():
    with open(TYPES_FILE, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    out = {}
    for t in data.get("types", []):
        if t.get("prefix"):
            out[t["prefix"]] = t.get("name", t["prefix"])
    return out


def iter_cards():
    for path in sorted(glob.glob(os.path.join(KNOWLEDGE, "*", "*.yaml"))):
        rel = os.path.relpath(path, KNOWLEDGE).replace(os.sep, "/")
        if rel.split("/")[0] in SKIP_DIRS:
            continue
        with open(path, encoding="utf-8") as f:
            try:
                card = yaml.safe_load(f)
            except yaml.YAMLError as e:
                print("  ! YAML 解析失败 %s: %s" % (rel, e))
                continue
        if isinstance(card, dict) and card.get("unit_id"):
            yield rel, card


def chapter_of(citation):
    c = str(citation or "").replace("\\", "/")
    head = c.split("/")[0]
    if head in SOURCE_ROOT_CHAPTERS:
        return SOURCE_ROOT_CHAPTERS[head]
    m = CH_RE.search(c)
    if m:
        name = m.group(2).strip()
        return ("第%s章 %s" % (m.group(1), name)).strip()
    if "总论" in c:
        return "总论"
    if "主编序" in c or "作者序" in c:
        return "序言"
    if "译后记" in c or "附记" in c:
        return "附记"
    m = re.search(r"full(\d+)", c)
    if m:
        name = "全文 %s" % m.group(1)
        return CHAPTER_ALIAS.get(name, name)
    return "其他来源"


_SOURCE_INDEX = {}


def source_chapter_index(src):
    """把来源目录下的分章全文拼成一条串，用于给丢了章节信息的 citation 补章节。

    返回 (去空白后的全文, [(起, 止, 章节名)])。
    """
    if src in _SOURCE_INDEX:
        return _SOURCE_INDEX[src]
    base = os.path.join(SOURCES, src)
    parts, spans, pos = [], [], 0
    for path in sorted(glob.glob(os.path.join(base, "*", "*.md"))):
        try:
            with open(path, encoding="utf-8") as f:
                text = f.read()
        except OSError:
            continue
        rel = os.path.relpath(path, base).replace(os.sep, "/")
        ch = chapter_of(rel)
        body = re.sub(r"\s+", "", text)
        parts.append(body)
        spans.append((pos, pos + len(body), ch))
        pos += len(body)
    _SOURCE_INDEX[src] = ("".join(parts), spans)
    return _SOURCE_INDEX[src]


def chapter_from_quote(src, quotes):
    """用卡片自己的证据原文在来源全文里定位分章；定不到返回 None。

    比猜可靠：命中位置落在哪个分章文件里，就是哪一章，可回原文核对。
    """
    text, spans = source_chapter_index(src)
    if not text:
        return None
    for q in quotes:
        nq = re.sub(r"\s+", "", str(q or ""))
        if len(nq) < 6:
            continue
        at = text.find(nq)
        if at < 0:
            continue
        for start, end, ch in spans:
            if start <= at < end:
                return ch
    return None


_SOURCE_LINES = {}


def source_lines(src):
    """把来源目录下各分章文件按行读进来（去空白），用于按行号回定位。"""
    if src in _SOURCE_LINES:
        return _SOURCE_LINES[src]
    base = os.path.join(SOURCES, src)
    out = []
    for path in sorted(glob.glob(os.path.join(base, "*", "*.md"))):
        try:
            with open(path, encoding="utf-8") as f:
                lines = f.read().splitlines()
        except OSError:
            continue
        ch = chapter_of(os.path.relpath(path, base).replace(os.sep, "/"))
        out.append((ch, [re.sub(r"\s+", "", x) for x in lines]))
    _SOURCE_LINES[src] = out
    return out


def chapter_from_locator(src, locator, quotes):
    """引文只给了卷根 + 行号（无分章路径）时，用「那一行原文里是否有这句证据」定位分章。

    行的编号是分章文件内部的，所以把每个分章文件同一行取出来比对：
    只有唯一一章命中才采信，多章命中视为有歧义、返回 None，不猜。
    """
    m = re.search(r"(\d+)", str(locator or ""))
    if not m:
        return None
    ln = int(m.group(1))
    if ln < 1:
        return None
    keys = []
    for q in quotes:
        k = re.sub(r"\s+", "", str(q or "")).strip("…—–-.·,，。、：:；;")
        if len(k) >= 2:
            keys.append(k[:24])
    if not keys:
        return None
    hits = []
    for ch, rows in source_lines(src):
        if ln - 1 >= len(rows):
            continue
        row = rows[ln - 1]
        if any(k in row for k in keys) and ch not in hits:
            hits.append(ch)
    return hits[0] if len(hits) == 1 else None


def chapter_catalogue():
    """来源目录里出现过的全部分章名（含尚未摄入卡片的章），供侧栏目录补全。"""
    names = set()
    for src in sorted(os.listdir(SOURCES)):
        base = os.path.join(SOURCES, src)
        if not os.path.isdir(base):
            continue
        m = re.fullmatch(r"full(\d+)", src)
        if m:
            key = "全文 %s" % m.group(1)
            names.add(CHAPTER_ALIAS.get(key, key))
            continue
        for d in sorted(os.listdir(base)):
            if not os.path.isdir(os.path.join(base, d)):
                continue
            ch = chapter_of(d)
            # 目录本身不是知识，列出来只是噪音
            if ch not in ("其他来源", "目录", "参考文献", "参考书目"):
                names.add(ch)
    return names


def walk_refs(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in SKIP_KEYS:
                continue
            here = "%s.%s" % (path, k) if path else k
            if isinstance(v, (str, int)) and ("ref" in k or k == "participants"):
                yield here, k, v
            elif isinstance(v, list) and ("ref" in k or k == "participants"):
                for item in v:
                    if isinstance(item, str):
                        yield here, k, item
            elif isinstance(v, (dict, list)):
                for got in walk_refs(v, here):
                    yield got
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            for got in walk_refs(item, "%s[%d]" % (path, i)):
                yield got


def predicate_of(field):
    name = field.rsplit(".", 1)[-1]
    name = re.sub(r"\[\d+\]$", "", name)
    return re.sub(r"_refs?$", "", name) or field


def evidence_texts(card):
    """返回 [(kind, text)]：卡片自证的原文证据，共现边只从这些文本里抽。"""
    out = []
    for p in (card.get("provenance") or []):
        if not isinstance(p, dict):
            continue
        for f in ("quote", "paraphrase"):
            v = p.get(f)
            if v:
                out.append((f, str(v)))
    for f in ("summary", "definition"):
        v = card.get(f)
        if v:
            out.append((f, str(v)))
    return out


# 歧义短名书卡（按 unit_id 精确指定，不按 label 字符串）。
# 这些书卡的 label 同时是高频通用词/普通名词，若按裸词面匹配会把大量
# 无关卡片误连到它们（例：书《世纪》wrk-0458 的「世纪」被「公元前10世纪」
# 误触发；书《家具》wrk-0032 的「家具」被「一套家具」误触发，产生上千条伪边）。
#
# 关键：规则按 unit_id 而非 label 施加。因为同一 label 可能同时挂书卡与
# 术语卡/地点卡（如「工业设计」= wrk-0028 书 + trm-0062 术语），
# 若按字符串全局加规则会误伤术语卡的正当共现。这里只在命中的 id 集合
# 完全落在受控书卡集合内时才收紧边界。
#
# 判定口径：某 label 在全部证据文本里「普通名词用法」远多于「《X》书名用法」
# （普遍 90%+），且该 label 独占一张 work 卡。符合者列入。
STRICT_BOOKS = {
    "wrk-0458",  # 世纪（The Century）
    "wrk-0032",  # 家具
    "wrk-0379",  # 生活
    "wrk-0979",  # 城市
    "wrk-0160",  # 新闻
    "wrk-0701",  # 关于家具
    "wrk-0551",  # 公报
    "wrk-0762",  # 和谐
    "wrk-0926",  # 解放
    "wrk-0774",  # 世界各地
    "wrk-0764",  # 视觉诗
    "wrk-0759",  # 行动
    "wrk-0548",  # 澳大利亚人（报名，label 又常被用作普通名词「澳大利亚人」）
}


# 子串误命中陷阱：某张短术语卡的 label 恰好是另一常用词的子串，而那个长词
# 在库里没有独立 KU 卡，裸词面匹配就会从长词中间命中，把无关卡片误连到短名卡。
# 例：trm-0076「法家」（先秦学派）是「书法家」的后二字，库内无「书法家」卡，
# 王羲之/怀素/库法体等 54 条边的唯一证据都是「书法家」，与法家学派毫无关系。
# 同 STRICT_BOOKS，按 unit_id 精确指定，不按 label 字符串全局收紧。
SUBSTRING_TRAPS = {
    "trm-0076": ("书法家",),  # 法家（战国诸子）≠ 书法家（书写者）
    "trm-0472": ("斯柯达",),  # 柯达（Kodak）≠ 斯柯达（Škoda）
    "plc-0089": ("福图拉",),  # 图拉（Tula 城）≠ 福图拉（Futura 字体）
}

# 别名黑名单：某些卡的 label_alt 恰好是通用词/普通形容词，若把它写进名字
# 索引，文本里该词的普通用法就会误连到这张卡。与 SUBSTRING_TRAPS 按卡精确
# 指定，建索引时跳过这些别名；卡本身的 label 仍保留。
# 例：wrk-0548《澳大利亚人报》的异写别名 Australian 是裸英文形容词，
# 「Australian Glass Company / Australian Art」里的 Australian 并非该报。
ALT_TRAPS = {
    "wrk-0548": ("Australian",),
    # 匈牙利前卫杂志《今天》(Ma) 的两字母缩写 Ma：裸词面会在 Maria / Magazine /
    # Martin / Machines 等 236 种更长单词内部命中，一度凭空造出 764 条伪边。
    # 该刊在正文里一律写作《今天》，丢掉别名不影响可核查性。
    "wrk-1556": ("Ma",),
}

# 短拉丁名的词边界：五个字母以内的纯拉丁名多是缩写/短名（Ma、Libra、GPO），
# 汉字文本里又常与英文词紧邻，裸词面匹配会从更长单词内部命中——「天秤体」
# 的 Libra 有 83 次全部来自「Library of Congress」的版权行，「伯尔尼」的 Bern
# 全部来自 Bernhard / Bernard 人名。故纯拉丁名长度 ≤5 时，只有左右都不是
# ASCII 字母才算一次真提及。六个字母以上的完整词（Berlin、Cotswold）保留
# 复数与派生形式（Berliner、Cotswolds）的既有匹配，不做此收紧。
ASCII_NAME = re.compile(r"^[A-Za-z][A-Za-z0-9 .&'-]*$")
ASCII_SHORT_MAX = 5


def ascii_embedded(nm, text, i0):
    if len(nm) > ASCII_SHORT_MAX or not ASCII_NAME.match(nm):
        return False
    prev = text[i0 - 1] if i0 > 0 else ""
    nxt = text[i0 + len(nm)] if i0 + len(nm) < len(text) else ""
    return (prev.isascii() and prev.isalpha()) or (nxt.isascii() and nxt.isalpha())


def trapped_at(uid, nm, text, i0):
    """本次 nm 在 text[i0] 的出现是否落在 uid 的某个陷阱词内部。"""
    for w in SUBSTRING_TRAPS.get(uid, ()):
        off = w.find(nm)
        if 0 < off < len(w) and i0 >= off and text[i0 - off:i0 - off + len(w)] == w:
            return True
    return False


def match_ids(nm, text, i0, ids):
    """返回本次出现允许建共现边的 unit_id 集合（三道过滤，均按 unit_id 施加）。

    1. 短拉丁名词内命中：Libra 之于 Library、Ma 之于 Maria，一律不认；
    2. 子串陷阱：「法家」嵌在「书法家」内部时不认；
    3. 歧义短名书卡：必须《X》/〈X〉完整书名号成对才算。
    其余情况原样放行，保持既有共现语义不变。
    """
    if ascii_embedded(nm, text, i0):
        return set()
    kept = {u for u in ids if not trapped_at(u, nm, text, i0)}
    if not kept:
        return set()
    if not kept <= STRICT_BOOKS:
        return kept
    prev = text[i0 - 1] if i0 > 0 else ""
    nxt = text[i0 + len(nm)] if i0 + len(nm) < len(text) else ""
    # 完整书名《X》才算；「10世纪」「大城市」「一套家具」以及
    # 《世纪末的维也纳》这类以歧义词开头的其他书名都不算。
    if prev in ("《", "〈") and nxt in ("》", "〉"):
        return kept
    return set()


def stamp_of(files):
    h = hashlib.sha1()
    for p in files:
        try:
            st = os.stat(p)
        except OSError:
            continue
        h.update(("%s|%d|%d;" % (os.path.basename(p), st.st_mtime_ns, st.st_size)).encode("utf-8"))
    return h.hexdigest()[:12]


def knowledge_files():
    files = [TYPES_FILE]
    files += sorted(glob.glob(os.path.join(KNOWLEDGE, "*", "*.yaml")))
    return files


# ---------------------------------------------------------------- 图构建

def build():
    prefixes = load_prefixes()
    id_re = re.compile(r"^(?:%s)-\d{4}$" % "|".join(sorted(prefixes, key=len, reverse=True)))
    type_of = lambda uid: prefixes.get(uid.split("-")[0], "unknown")

    cards = list(iter_cards())
    nodes, index = [], {}
    name2ids = collections.defaultdict(set)
    by_locator = collections.Counter()  # 靠行号补出章节的条数（按章节计）

    for rel, card in cards:
        uid = str(card["unit_id"])
        label = str(card.get("label") or uid).strip()
        chs = collections.Counter()
        cits = []
        provs = [p for p in (card.get("provenance") or []) if isinstance(p, dict)]
        # 卡片自己的证据原文，用于给丢了分章路径的 citation 回原书定位
        quotes = [p.get("quote") or p.get("paraphrase") for p in provs]
        for p in provs:
            cit = str(p.get("citation") or "")
            loc = str(p.get("locator") or "")
            ch = chapter_of(cit)
            if ch == "其他来源" and cit and "/" not in cit and os.path.isdir(os.path.join(SOURCES, cit)):
                ch = chapter_from_quote(cit, quotes) or ch
                if ch == "其他来源":
                    # 原文短到无法在全文里唯一命中（如「在苏黎世」）时，退回按行号定位
                    ch = chapter_from_locator(cit, loc, quotes) or ch
                    if ch != "其他来源":
                        by_locator[ch] += 1
            chs[ch] += 1
            if cit:
                cits.append({"c": cit, "l": loc})
        chapter = chs.most_common(1)[0][0] if chs else "其他来源"
        alt = []
        for a in (card.get("label_alt") or []):
            v = a.get("value") if isinstance(a, dict) else a
            if v:
                alt.append(str(v).strip())
        node = {
            "id": uid,
            "label": label,
            "type": type_of(uid),
            "chapter": chapter,
            "chapters": [{"n": k, "c": v} for k, v in chs.most_common()],
            "summary": str(card.get("summary") or card.get("definition") or "").strip(),
            "alt": alt[:3],
            "ev": card.get("evidence_status"),
            "ver": card.get("version"),
            "cit": cits[:4],
            "file": "04-knowledge/" + rel,
        }
        nodes.append(node)
        index[uid] = node
        name2ids[label].add(uid)
        for a in alt:
            if a and a not in ALT_TRAPS.get(uid, ()):
                name2ids[a].add(uid)

    # ---- 共现：名字索引（按首字分桶、桶内长名优先，实现最长匹配）
    buckets = collections.defaultdict(list)
    for nm, ids in name2ids.items():
        if len(nm) < 2 or not re.search(r"[\w\u4e00-\u9fff]", nm):
            continue
        buckets[nm[0]].append((nm, ids))
    for k in buckets:
        buckets[k].sort(key=lambda t: -len(t[0]))

    pair_w = collections.Counter()
    pair_ev = collections.defaultdict(set)
    for rel, card in cards:
        src = str(card["unit_id"])
        own = set(name2ids.get(str(card.get("label") or "").strip(), set())) | {src}
        for i, (kind, text) in enumerate(evidence_texts(card)):
            i0, n = 0, len(text)
            while i0 < n:
                cand = buckets.get(text[i0])
                if cand:
                    for nm, ids in cand:
                        if text.startswith(nm, i0):
                            hit = match_ids(nm, text, i0, ids)
                            if hit and not (hit & own):
                                for u in hit:
                                    if u in index:
                                        key = (src, u) if src < u else (u, src)
                                        pair_ev[key].add(i)
                                        pair_w[key] += 1
                            i0 += len(nm)
                            break
                    else:
                        i0 += 1
                    continue
                i0 += 1

    edges = []
    for (a, b), w in pair_w.items():
        edges.append({"s": a, "t": b, "w": min(8, len(pair_ev[(a, b)])), "k": "co"})

    # ---- 显式引用
    ref_seen = set()
    dangling = []
    for rel, card in cards:
        src = str(card["unit_id"])
        for field, key, val in walk_refs(card):
            v = str(val).strip()
            if not id_re.match(v) or v == src:
                continue
            pred = predicate_of(field)
            if v not in index:
                dangling.append({"from": src, "to": v, "p": pred})
                continue
            sig = (src, v, pred)
            if sig in ref_seen:
                continue
            ref_seen.add(sig)
            edges.append({"s": src, "t": v, "w": 3, "k": "ref", "p": pred})

    # ---- 同名重复
    for nm, ids in name2ids.items():
        if len(ids) > 1 and len(nm) >= 2:
            ids = sorted(ids)
            for i in range(len(ids)):
                for j in range(i + 1, len(ids)):
                    edges.append({"s": ids[i], "t": ids[j], "w": 1, "k": "dup"})

    # 同一条边只保留优先级最高的一类
    prio = {"ref": 3, "dup": 2, "co": 1}
    merged = {}
    for e in edges:
        key = tuple(sorted((e["s"], e["t"])))
        cur = merged.get(key)
        if cur is None or prio[e["k"]] > prio[cur["k"]]:
            if cur is not None and cur["k"] == "co" and e["k"] != "co":
                e["w"] = max(e["w"], cur["w"])
            merged[key] = e
        elif e["k"] == cur["k"] and e["k"] == "co":
            cur["w"] = min(8, cur["w"] + e["w"])
    edges = list(merged.values())

    # ---- 度数
    deg = collections.Counter()
    wsum = collections.Counter()
    for e in edges:
        deg[e["s"]] += 1
        deg[e["t"]] += 1
        wsum[e["s"]] += e["w"]
        wsum[e["t"]] += e["w"]
    for n in nodes:
        n["deg"] = deg.get(n["id"], 0)
        n["ws"] = wsum.get(n["id"], 0)

    by_type = collections.Counter(n["type"] for n in nodes)
    by_ch = collections.Counter(n["chapter"] for n in nodes)
    isolated = sum(1 for n in nodes if n["deg"] == 0)

    def ch_key(name):
        m = CH_RE.match(name)
        if m:
            return (1, int(m.group(1)), name)
        if name in CHAPTER_ORDER:
            return (0, CHAPTER_ORDER.index(name), name)
        return (2, 0, name)

    meta = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "stamp": stamp_of(knowledge_files()),
        "card_count": len(nodes),
        "edge_count": len(edges),
        "co_count": sum(1 for e in edges if e["k"] == "co"),
        "ref_count": sum(1 for e in edges if e["k"] == "ref"),
        "dup_count": sum(1 for e in edges if e["k"] == "dup"),
        "isolated": isolated,
        "by_type": dict(sorted(by_type.items(), key=lambda kv: -kv[1])),
        "by_chapter": {k: v for k, v in sorted(by_ch.items(), key=lambda kv: ch_key(kv[0]))},
        "chapters": sorted(chapter_catalogue() | set(by_ch), key=ch_key),
        "by_locator": dict(by_locator),
        "dangling": dangling[:40],
        "source": "04-knowledge/*/*.yaml",
    }

    data = {
        "meta": meta,
        "types": [
            {"name": t, "label": TYPE_LABELS.get(t, t), "color": TYPE_COLORS.get(t, "#8b9bb4"),
             "count": by_type.get(t, 0)}
            for t in sorted(by_type, key=lambda t: -by_type[t])
        ],
        "nodes": nodes,
        "edges": edges,
    }
    return data


# ---------------------------------------------------------------- 输出

def write_outputs(data, out_dir, with_html=True):
    os.makedirs(out_dir, exist_ok=True)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    safe = payload.replace("</", "<\\/")

    with open(os.path.join(out_dir, "graph-data.json"), "w", encoding="utf-8") as f:
        f.write(payload)
    with open(os.path.join(out_dir, "graph-data.js"), "w", encoding="utf-8") as f:
        f.write("window.__KG__=" + safe + ";\n")

    if with_html and os.path.exists(TEMPLATE):
        with open(TEMPLATE, encoding="utf-8") as f:
            tpl = f.read()
        html = tpl.replace("/*__DATA__*/null", safe)
        with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(html)


def report(data):
    m = data["meta"]
    print("  卡片 %d · 连线 %d（共现 %d / 明示 %d / 同名 %d）· 孤立 %d"
          % (m["card_count"], m["edge_count"], m["co_count"], m["ref_count"],
             m["dup_count"], m["isolated"]))
    print("  类型:", ", ".join("%s=%d" % (k, v) for k, v in m["by_type"].items()))
    if m["dangling"]:
        print("  dangling %d 条（指向不存在的 unit，已忽略）" % len(m["dangling"]))
    if m.get("by_locator"):
        print("  按行号补出章节: %s" % ", ".join("%s=%d" % (k, v) for k, v in m["by_locator"].items()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--watch", action="store_true", help="轮询 04-knowledge，变化即重建")
    ap.add_argument("--serve", nargs="?", const=8765, type=int, help="构建后启动本地 http 服务")
    ap.add_argument("--interval", type=float, default=0.8, help="watch 轮询间隔秒")
    args = ap.parse_args()

    out_dir = args.out if os.path.isabs(args.out) else os.path.join(ROOT, args.out)

    def once(first=False):
        t0 = time.time()
        data = build()
        write_outputs(data, out_dir)
        print("[%s] 构建完成 %.2fs → %s" % (time.strftime("%H:%M:%S"), time.time() - t0,
                                          os.path.relpath(out_dir, ROOT)))
        report(data)
        return data["meta"]["stamp"]

    stamp = once(True)

    if args.serve:
        import http.server
        import socketserver
        import threading
        import webbrowser

        port = args.serve

        class H(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *a, **kw):
                super().__init__(*a, directory=out_dir, **kw)

            def log_message(self, *a):
                pass

        socketserver.TCPServer.allow_reuse_address = True
        httpd = None
        for p in range(args.serve, args.serve + 20):
            try:
                httpd = socketserver.TCPServer(("127.0.0.1", p), H)
                port = p
                break
            except OSError:
                continue
        if httpd is None:
            print("  端口 %d-%d 都被占用，用 --serve <端口> 换一个" % (args.serve, args.serve + 19))
            return 1
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        url = "http://127.0.0.1:%d/index.html" % port
        print("  本地服务: %s  （Ctrl+C 退出）" % url)
        try:
            webbrowser.open(url)
        except Exception:
            pass
        if not args.watch:
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("  已停止")
            return 0

    if args.watch:
        print("  监视 04-knowledge …（Ctrl+C 退出）")
        try:
            while True:
                time.sleep(args.interval)
                cur = stamp_of(knowledge_files())
                if cur == stamp:
                    continue
                # 卡片可能正在写入：等它稳定下来再构建，避免半写文件触发连续重建
                time.sleep(0.6)
                if stamp_of(knowledge_files()) != cur:
                    continue
                stamp = once()
        except KeyboardInterrupt:
            print("  已停止")
    return 0


if __name__ == "__main__":
    sys.exit(main())
