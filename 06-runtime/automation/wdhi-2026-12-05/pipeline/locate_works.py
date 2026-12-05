#!/usr/bin/env python3
"""Locate source lines for `work` candidates: book-title / caption-type locator.

work 队列的 label 多为“描述性概括”（如“携鞋丘比特店铺标识”“麦价与周工资时间序列图”），
整名逐字命中率实测约 3%，prepare_batch 的三级命中对它基本失效。

本定位器不求整名命中，而是找“源文对该作品的最规范称法”，按以下锚点打分：

  1. 图号       label 含「图8.13」→ 定位同号图注行（269 条图注行是全库最规范的图版出处）
  2. 题名       label 含《…》→ 整名命中（书名号写法 + 去书名号写法）
  3. 拉丁名     label 括注或裸串中的拉丁标题 → 整名命中（忽略大小写/多余空格）
  4. 中文核心   去括注、去书名号后的主干 → 整名命中
  5. 关键词     核心名切出的 2—4 字片段 → 同段共现，按命中的片段数计分

只读。不改账本、不建卡、不写知识库。

Usage:
  python locate_works.py --worksheet worksheet-AV.jsonl --out review-AV.tsv [--json review-AV.jsonl]
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SOURCES: dict[str, list[str]] = {}
for f in (ROOT / '02-sources').rglob('*.md'):
    SOURCES[f.relative_to(ROOT).as_posix()] = f.read_text(encoding='utf-8').split('\n')

FIG_RE = re.compile(r'图\s*(\d{1,2})\s*[.．·]\s*(\d{1,2})')
CAP_RE = re.compile(r'^\s*图\s*(\d{1,2})\s*[.．·]\s*(\d{1,2})\s*[：:]\s*(.*)$')
PAREN_RE = re.compile(r'[（(]([^)）]{1,100})[)）]')

# 作品类型通用尾词：切掉它得到的“主体词”仍可作为关键词
GEN_TAIL = ('广告', '海报', '标识', '插图', '图版', '系列', '图案', '纹样', '作品',
            '封面', '扉页', '设计', '组画', '草图', '手稿', '画作', '雕塑', '浮雕')

# 概括性填充词：不参与关键词
FILLER = ('图', '版', '的', '与', '和', '及', '为', '所', '其', '该', '此', '年')


def fig_ids(label: str) -> list[str]:
    return [f'{int(a)}.{int(b):02d}' for a, b in FIG_RE.findall(label)]


def titles(label: str) -> list[str]:
    out = [m.group(1).strip() for m in re.finditer(r'《([^》]{1,80})》', label)]
    return [x for x in out if len(x) >= 2]


def latins(label: str) -> list[str]:
    out = []
    for m in PAREN_RE.finditer(label):
        for part in re.split(r'[／/、,;；]', m.group(1)):
            part = part.strip(' ，。;；:：')
            if len(part) >= 4 and re.search(r'[A-Za-z]{3}', part):
                out.append(part)
    bare = PAREN_RE.sub('', label).replace('《', '').replace('》', '')
    for m in re.finditer(r"[A-Za-z][A-Za-z'’.\-\s]{3,70}", bare):
        s = re.sub(r'\s+', ' ', m.group(0)).strip(' .-')
        if len(s) >= 4 and re.search(r'[A-Za-z]{3}', s):
            out.append(s)
    return list(dict.fromkeys(out))


def cjk_core(label: str) -> str:
    s = PAREN_RE.sub('', label).replace('《', '').replace('》', '')
    return s.strip(' ，。；：、')


def keywords(core: str) -> list[str]:
    parts = re.split(r'[与和及的、，。；：—\-·—/]+', core)
    out: list[str] = []
    for p in parts:
        p = p.strip()
        if len(p) < 2:
            continue
        if 2 <= len(p) <= 10:
            out.append(p)
        else:
            out.append(p[:5])
            out.append(p[-5:])
    for p in list(out):
        for g in GEN_TAIL:
            if p.endswith(g) and len(p) - len(g) >= 2:
                out.append(p[:-len(g)])
                break
    seen = set()
    res = []
    for x in out:
        x = x.strip()
        if len(x) < 2 or x in seen or x in FILLER:
            continue
        # 纯通用词（自身就是尾词）不作为关键词
        if x in GEN_TAIL:
            continue
        seen.add(x)
        res.append(x)
    return res


def caption_title(text: str) -> str | None:
    m = CAP_RE.match(text)
    if not m:
        return None
    rest = m.group(3)
    seg = re.split(r'[，,；;。]', rest)[0].strip()
    return seg or None


def bigrams(s: str) -> set[str]:
    """字符级 2-gram，用作与源行的无分词相似度。"""
    s = re.sub(r'[^\u4e00-\u9fffA-Za-z0-9]', '', s or '')
    return {s[i:i + 2] for i in range(len(s) - 1)}


def anchors_of(label: str, ctx: str = '') -> dict:
    """锚点来自 label + 上下文（paraphrase/summary）。

    候选 label 多为编者概括，源文里没有这个词；但 paraphrase/summary 是
    抽取时对该段原文的转写，含图号（「图3.02」）、人名地名等源文实词，
    是比 label 更可靠的锚。
    """
    both = f'{label} {ctx}'.strip()
    core = cjk_core(label)
    return {'figs': fig_ids(both), 'titles': titles(both),
            'latins': latins(both), 'core': core, 'kws': keywords(core),
            'bg': bigrams(f'{label} {ctx}')}


def score_line(text: str, anchors: dict) -> tuple[int, list[str]]:
    s, hits = 0, []
    m = CAP_RE.match(text)
    if m and anchors['figs']:
        fid = f'{int(m.group(1))}.{int(m.group(2)):02d}'
        if fid in anchors['figs']:
            s += 100
            hits.append(f'fig:{fid}')
    elif anchors['figs']:
        # 正文里以（图X.YY）引用同一图版
        ids = {f'{int(a)}.{int(b):02d}' for a, b in FIG_RE.findall(text)}
        common = ids & set(anchors['figs'])
        if common:
            s += 60
            hits.append('figref:' + ','.join(sorted(common)))
    for t in anchors['titles']:
        if t in text:
            s += 80
            hits.append(f'title:{t}')
    low = text.lower()
    for x in anchors['latins']:
        if x and re.sub(r'\s+', ' ', x).lower() in re.sub(r'\s+', ' ', low):
            s += 70
            hits.append(f'latin:{x}')
    core = anchors['core']
    if core and len(core) >= 3 and core in text:
        s += 65
        hits.append(f'core:{core}')
    kc = sum(1 for k in anchors['kws'] if k in text)
    if kc >= 2:
        s += kc * 8
        hits.append(f'kw:{kc}')
    ov = len(anchors['bg'] & bigrams(text))
    if ov >= 3:
        s += min(ov * 2, 50)
        hits.append(f'bg:{ov}')
    return s, hits


def resolve_files(src: str) -> list[str]:
    """声明文件优先；若是重名 full.md，取同名全集。"""
    src = src.replace('\\', '/').strip()
    if src in SOURCES:
        return [src] + [k for k in SOURCES if k.endswith('/' + src.split('/')[-1]) and k != src]
    hits = [k for k in SOURCES if k.endswith('/' + src.split('/')[-1])]
    return hits


BLK_RE = re.compile(r':L(\d+)(?:-L(\d+))?')


def block_rng(locator: str) -> tuple[int, int] | None:
    m = BLK_RE.search(locator or '')
    if not m:
        return None
    a = int(m.group(1))
    b = int(m.group(2) or m.group(1))
    if b < a:
        a, b = b, a
    return (a, min(b, a + 80))


def locate(label: str, locator: str, ctx: str = '', topk: int = 6) -> list[dict]:
    anchors = anchors_of(label, ctx)
    path = locator.split(':')[0].replace('\\', '/').strip()
    files = resolve_files(path)
    blk = block_rng(locator)
    blk_src = files[0] if files else None
    rows: list[dict] = []
    for k in files:
        lines = SOURCES[k]
        for i, text in enumerate(lines, 1):
            text = text.strip()
            if len(text) < 4:
                continue
            sc, hits = score_line(text, anchors)
            isblk = bool(blk and k == blk_src and blk[0] <= i <= blk[1])
            if isblk:
                sc += 12
                hits = hits + ['blk']
            if sc <= 0:
                continue
            rows.append({'src': k, 'line': i, 'score': sc, 'hits': hits,
                         'kind': 'caption' if CAP_RE.match(text) else 'body',
                         'cap_title': caption_title(text), 'text': text})
    if not any(r['score'] >= 40 for r in rows):
        # 声明文件无高可信命中 → 全库兜底（标注 wide），只保留高分项
        for k, lines in SOURCES.items():
            if k in files:
                continue
            for i, text in enumerate(lines, 1):
                text = text.strip()
                if len(text) < 4:
                    continue
                sc, hits = score_line(text, anchors)
                if sc >= 60:
                    rows.append({'src': k, 'line': i, 'score': sc, 'hits': hits,
                                 'kind': 'caption' if CAP_RE.match(text) else 'body',
                                 'cap_title': caption_title(text), 'text': text,
                                 'wide': True})
    # 去重（同 src:line）后按分数降序、图注优先
    best: dict[tuple, dict] = {}
    for r in rows:
        key = (r['src'], r['line'])
        if key not in best or r['score'] > best[key]['score']:
            best[key] = r
    out = sorted(best.values(), key=lambda r: (-r['score'], r['kind'] != 'caption', r['line']))
    return out[:topk]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--worksheet', required=True)
    ap.add_argument('--out', required=True, help='TSV review sheet')
    ap.add_argument('--json', default=None, help='optional JSONL with full rows')
    ap.add_argument('--topk', type=int, default=6)
    args = ap.parse_args()

    ws = [json.loads(l) for l in Path(args.worksheet).read_text(encoding='utf-8').splitlines() if l.strip()]
    tsv, js = [], []
    stats = {'caption': 0, 'title': 0, 'latin': 0, 'core': 0, 'none': 0}
    with open(args.out, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('cid\t等级\t来源:行\t分数\t图号\t源文题名\t命中锚\t源行文本\n')
        for w in ws:
            ctx = ' '.join([p for p in (w.get('paraphrase') or []) if p] +
                           ([w['summary']] if w.get('summary') else []))
            rows = locate(w['label'], w.get('locator') or '', ctx, args.topk)
            if not rows:
                stats['none'] += 1
                fh.write(f"{w['candidate_id']}\tNONE\t-\t0\t-\t-\t-\t-\n")
                js.append({'candidate_id': w['candidate_id'], 'label': w['label'], 'rows': []})
                continue
            top = rows[0]
            hits = top['hits']
            level = 'CAP' if any(h.startswith('fig') for h in hits) else \
                    'TITLE' if any(h.startswith('title') for h in hits) else \
                    'LATIN' if any(h.startswith('latin') for h in hits) else \
                    'CORE' if any(h.startswith('core') for h in hits) else 'KW'
            stats[{'CAP': 'caption', 'TITLE': 'title', 'LATIN': 'latin',
                   'CORE': 'core', 'KW': 'core'}[level]] += 1
            for r in rows:
                fh.write(f"{w['candidate_id']}\t{level}\t{r['src'].split('/')[-2] + '/' + r['src'].split('/')[-1]}:{r['line']}\t"
                         f"{r['score']}\t{r['cap_title'] or '-'}\t{r['kind']}\t{';'.join(r['hits'])}\t{r['text'][:300]}\n")
            js.append({'candidate_id': w['candidate_id'], 'label': w['label'], 'level': level,
                       'rows': rows})
    if args.json:
        Path(args.json).write_text('\n'.join(json.dumps(o, ensure_ascii=False) for o in js) + '\n',
                                  encoding='utf-8')
    print(f'located {len(ws)} -> {args.out}')
    print('levels:', stats)


if __name__ == '__main__':
    main()
