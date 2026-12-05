#!/usr/bin/env python3
"""书目/著作条目的字段级定位（只读），产出草稿 adj 供 Agent 复核。

思路：先在行内**抽出结构化字段**，再用归一化书名去匹配字段，而不是在整行里
乱找子串——后者会把作者名误当书名（如 `ThomasRichards`、`PhoebeStanton`）。

字段来源两路：
  1) 纯书目行（行首为拉丁人名）：按 `. ` 切段 → seg0=作者，seg1=书名，其后=出版项；
  2) 正文行：`《…》` 内的中文书名、`（…）`/`(…)` 内的拉丁书名。

命中后 label 取字段原文（逐字），草稿 summary 用同行的作者/出版项或上下文撰写。
"""
from __future__ import annotations
import argparse
import json
import re
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SOURCES = {f.relative_to(ROOT).as_posix(): f.read_text(encoding='utf-8').split('\n')
           for f in (ROOT / '02-sources/2026-margolin-world-design-history-i').rglob('*.md')}
CITE = re.compile(r'^[A-Z][A-Za-z\.\'’\-]+,\s')
ZH_TITLE = re.compile(r'《([^》]{2,140})》')
LAT_PAREN = re.compile(r'[（(]([A-Za-z][^）)]{3,150})[）)]')


def norm(s: str) -> str:
    s = unicodedata.normalize('NFKC', s).lower()
    return ''.join(c for c in s if c.isalnum())


def is_imprint(s: str) -> bool:
    """出版项：年份必须出现在冒号之后（“地: 出版社, 年”），或紧跟逗号在句末。

    只凭“含年份”判断会把主书名里的年代（``…Western Europe, 1830 1914``）误判为出版项，
    进而把真正的出版项（``New York: St. Martin's Press, 1983``）当成书名。
    """
    m = re.search(r'(1[5-9]\d{2}|20\d{2})(?!\d)', s)
    if not m or ',' not in s:
        return False  # 出版项必带“出版社, 年”的逗号；书名里的年代不带
    if s.rfind(':', 0, m.start()) >= 0:
        return True
    return bool(re.search(r',\s*(1[5-9]\d{2}|20\d{2})(?!\d)\s*\.?$', s))


def is_nameish(s: str) -> bool:
    """作者段：词很少、且以“姓, 名”“缩写”或 and 续接的形式出现。"""
    toks = re.findall(r"[A-Za-z][A-Za-z.'’-]*", s)
    if not toks or len(toks) > 6:
        return False
    for t in toks:
        tl = t.lower()
        if tl in ('and', 'eds', 'ed', 'with', 'trans', 'comp', 'a', 'i'):
            continue
        if re.fullmatch(r"[A-Z]\.?", t):
            continue
        if t[0].isupper() and len(t) <= 12:
            continue
        return False
    if ',' in s or re.match(r'^(and|&|with)\b', s):
        return True
    if len(toks) == 1:
        return toks[0].lower() not in ('a', 'i')
    return False


VOL_END = re.compile(r'(?:,|\s)\s*(?:Vol|vol|No|no|Pt|pt)\.?$')


def cite_fields(text: str) -> list[dict]:
    """纯书目行的 作者/书名/出版项：按 '. ' 切段，书名取**第一个**非作者、非出版项段。"""
    m = re.search(r'[“"]([^“”"]{6,160})[,”"]', text)
    if m:
        return [{'kind': 'cite', 'title': m.group(1).strip(' ,;，。:：、'),
                 'author': text[:m.start()].strip(' ,，“"'),
                 'imprint': text[m.end():].strip(' ,“"')}]
    # 无句点的 "ed"/"eds" 会让作者与书名黏在一起
    text = re.sub(r'\b(eds?)\b(?!\.)\s+', r'\1. ', text, count=1)
    segs = [s.strip() for s in re.split(r'\.\s+', text) if s.strip()]
    if len(segs) < 2:
        return []

    def pick(ss: list[str]) -> int | None:
        for i in range(1, len(ss)):
            if not is_imprint(ss[i]) and not is_nameish(ss[i]):
                return i
        return None

    idx = pick(segs)
    if idx is None:
        # 书名与出版项被并成一段（"…Vol 5 ( … ) Oxford: Clarendon Press, 1958."）
        last = segs[-1]
        sp = re.search(r'(?<=[)\w.])\s(?=[A-Z][A-Za-z.]{2,28}:\s)', last)
        if sp and is_imprint(last):
            segs = segs[:-1] + [last[:sp.start()].strip(), last[sp.start():].strip()]
            idx = pick(segs)
    if idx is None or len(norm(segs[idx])) < 6:
        return []
    title, head = segs[idx], segs[:idx]
    # 卷次被句点切开："…, Vol. 2, 1860—1893"
    while idx + 1 < len(segs) and VOL_END.search(title) and re.match(r'^\d', segs[idx + 1]):
        idx += 1
        title = f'{title}. {segs[idx]}'
    # 书名尾部括注含年份（副题/出版信息）时去掉
    title = re.sub(r'\s*[(（][^)）]*1[5-9]\d{2}[^)）]*[)）]\s*$', '', title).strip()
    # 极短的首段（缩写 / 单姓）不并入书名
    while head and len(norm(head[-1])) <= 5 and not head[-1].endswith('ed') \
            and not is_nameish(head[-1]):
        title = f'{head[-1]}. {title}'
        head = head[:-1]
    title = title.strip(' ,;，。:：、')
    if len(norm(title)) < 6:
        return []
    return [{'kind': 'cite', 'title': title, 'author': '. '.join(head),
             'imprint': '. '.join(segs[idx + 1:]).strip()}]


def fields_of(text: str) -> list[dict]:
    """行内结构化字段：纯书目行取结构化的书名，正文行取《》／拉丁括注。"""
    out: list[dict] = []
    if CITE.match(text):
        out.extend(cite_fields(text))
    for m in ZH_TITLE.finditer(text):
        out.append({'kind': 'zh', 'title': m.group(1), 'span': m.span(1)})
    for m in LAT_PAREN.finditer(text):
        prev = text[m.start() - 1] if m.start() else ''
        if prev not in '》〉”"）)':
            continue  # 人名/机构括注，不是书名
        out.append({'kind': 'lat', 'title': m.group(1), 'span': m.span(1)})
    return out


def keys_for(label: str, para: str) -> list[str]:
    ks: list[str] = []
    # 候选 label 常写成「作者, 书名」或「作者《书名》」，两者都要拆出书名主体
    for m in re.finditer(r'《([^》]{2,120})》', label):
        ks.append(m.group(1))
        ks.append(m.group(0))
    stripped = re.sub(r'[（(][^）)]*[）)]', '', label)
    if ',' in stripped:
        for part in re.split(r',\s+', stripped):
            ks.append(part)
    for m in re.finditer(r'[（(]([^）)]{3,160})[）)]', label):
        inner = m.group(1)
        ks.append(inner)
        for part in re.split(r'[，,；;·]', inner):
            ks.append(part)
    ks.append(re.sub(r'[（(][^）)]*[）)]', '', label))
    ks.append(label)
    for m in re.finditer(r'[A-Za-z][A-Za-z0-9&:.,\'’\- ]{7,90}', para or ''):
        ks.append(m.group(0))
    out: list[str] = []
    for k in ks:
        k = re.sub(r'\s+', ' ', k).strip(' .;，。:：')
        nk = norm(k)
        if nk.isdigit():
            continue
        # 中文短名（《申报》《太阳》）保留；拉丁短名丢弃，避免把缩写当书名。
        if len(nk) < 6 and not re.search(r'[\u4e00-\u9fff]', k):
            continue
        if len(nk) < 2:
            continue
        if k not in out:
            out.append(k)
    return out


def score(nk: str, nf: str) -> float:
    if nk == nf:
        return 3.0
    if len(nk) >= 14 and len(nf) >= 14 and (nk in nf or nf in nk) \
            and min(len(nk), len(nf)) / max(len(nk), len(nf)) >= 0.3:
        return 2.0
    if len(nk) >= 12 and len(nf) >= 12:
        r = SequenceMatcher(None, nk, nf).ratio()
        if r >= 0.88:
            return 1.0 + r
    # 末档：前 18 字符相同（长书名后半被 OCR 或换行破坏时兜底）
    if len(nk) >= 20 and nf[:18] == nk[:18]:
        return 0.9
    return 0.0


def find(key: str):
    nk = norm(key)
    # 中文短名（《申报》《太阳》）归一化后只有 2—5 字，只能整名相等才算命中；
    # 拉丁短名依旧放弃，避免把作者名/缩写当书名。
    short_cjk = len(nk) < 6 and len(nk) >= 2 and bool(
        re.search(r'[\u4e00-\u9fff]', key) or re.search(r'《[^》]*\d', key))
    if len(nk) < 6 and not short_cjk:
        return None
    best = None
    for path, ls in SOURCES.items():
        for i, text in enumerate(ls, 1):
            for f in fields_of(text):
                # 书目书名常带副题（"主标题: 副标题"），候选多半只给主标题，
                # 因此主标题单独作为匹配单元，避免被副题稀释长度比。
                variants = [norm(f['title'])]
                if f['kind'] == 'cite' and ':' in f['title']:
                    main = norm(f['title'].split(':')[0])
                    if len(main) >= 12:  # 过短主标题（"New York"）会把任意出版地配进来
                        variants.append(main)
                s = max(score(nk, v) for v in variants)
                if short_cjk and s < 3.0:
                    continue
                # 拉丁字段的模糊匹配误报率高（作者名 vs 书名），只收精确/包含。
                if s < 2.0 and f['kind'] in ('cite', 'lat'):
                    continue
                if s <= 0:
                    continue
                prio = {'zh': 2, 'cite': 1, 'lat': 0}[f['kind']]
                rank = (round(s, 2), prio)
                if best is None or rank > best[0]:
                    best = (rank, path, i, f, text)
    return best


def find_cite_fallback(label: str, para: str):
    """兜底：只在“纯书目行”里按 token 命中率找条目（作者姓/书名关键词 + 年份）。"""
    toks = set()
    for src in (label, para or ''):
        for m in re.finditer(r'[A-Za-z][A-Za-z\-\'’]{3,}', src):
            toks.add(norm(m.group(0)))
        for m in re.finditer(r'(1[6-9]\d{2}|20\d{2})', src):
            toks.add(m.group(1))
    toks = {x for x in toks if len(x) >= 4}
    if not toks:
        return None
    best = None
    for path, ls in SOURCES.items():
        for i, text in enumerate(ls, 1):
            if not CITE.match(text) or len(text) > 400:
                continue
            nt = norm(text)
            hit = sum(1 for x in toks if x in nt)
            if hit < 2:
                continue
            rank = (hit, -len(text))
            if best is None or rank > best[0]:
                title = None
                for f in fields_of(text):
                    if f['kind'] == 'cite':
                        title = f
                        break
                if not title:
                    continue
                best = (rank, path, i, title, text)
    return best


def build_summary(f: dict, text: str) -> str:
    t = f['title']
    if f['kind'] == 'cite':
        imp = f['imprint'] or ''
        head = f'参考文献列 {f["author"]} 的《{t}》一条书目，'
        if not imp:
            return head + '出版项源文未完。'
        keep = max(20, 285 - len(head))
        if len(imp) > keep:
            imp = imp[:keep] + '…'
        return head + f'出版项作“{imp}”。'
    a, b = f['span']
    head = text[max(0, a - 46):a].replace('《', '')
    tail = text[b:b + 60].split('。')[0]
    tail = re.sub(r'^[）)]', '', tail)
    return f'文献综述提及{head}《{t}》' + (f'{tail}。' if tail else '。')


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--worksheet', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--draft', required=True)
    args = ap.parse_args()
    ws = [json.loads(l) for l in (ROOT / args.worksheet).read_text(encoding='utf-8').splitlines() if l.strip()]
    rows, draft, miss = [], [], []
    for w in ws:
        cid, label = w['candidate_id'], w['label']
        para = w['summary'] or ''
        hit, used = None, None
        for k in keys_for(label, para):
            hit = find(k)
            if hit:
                used = k
                break
        # 兜底按 token 命中率扫书目行误报率高（同名关键词、同公司名都会命中），
        # 宁可判 NO_HIT 交 Agent 逐条查源文，也不要静默错配。
        if not hit:
            miss.append(f'{cid} | {label} | {para[:110]}')
            rows.append(f'{cid}\tNO_HIT\t-\t{label}\t{para[:70]}')
            continue
        _, path, ln, f, text = hit
        d = {'cid': cid, 'src': path, 'line': ln, 'field': f['kind'],
             'title': f['title'], 'label': label, 'key': used,
             'summary_draft': build_summary(f, text),
             'context': (text[max(0, f.get('span', (0, 0))[0] - 40):f.get('span', (0, 0))[0] + 110]
                         if f['kind'] != 'cite' else text[:150])}
        draft.append(d)
        rows.append(f'{cid}\t{path.split("/")[-2][:8]}:{ln}\t{f["kind"]}\t{f["title"]}\t'
                    f'{d["summary_draft"][:120]}')
    (ROOT / args.out).write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
    (ROOT / args.draft).write_text(
        '\n'.join(json.dumps(d, ensure_ascii=False) for d in draft) + '\n',
        encoding='utf-8', newline='\n')
    print(f'{len(ws)} candidates: located={len(draft)}, miss={len(miss)}')
    for m in miss:
        print('  MISS', m)


if __name__ == '__main__':
    main()
