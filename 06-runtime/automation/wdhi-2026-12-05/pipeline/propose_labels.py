#!/usr/bin/env python3
"""为一批候选生成「源行 + 源文写法」提案，供 Agent 审阅（只提案，不落卡）。

机制（按置信度从高到低）：
  1. 候选 label 的核心（去括注）在某行逐字存在            -> AUTO
  2. 候选括注里的拉丁名在某行存在，取其前面紧邻的中文段  -> LATIN
  3. 核心与该行中文序列的最长公共子串 >= 3 字            -> LCS
  4. 都不成立                                           -> NA（需人工）

输出 review-XX.tsv：cid / 级别 / 文件:行 / 提案 label / 源行片段，供 Agent 批量审阅；
审阅结果写成 overrides-XX.json 交给 adj_entity_data.py。

用法：
  python pipeline/propose_labels.py --type institution --worksheet worksheet-AS.jsonl \
      --out review-AS.tsv
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from locate_citations import SOURCES  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
BATCH_DIR = ROOT / '06-runtime/automation/wdhi-2026-12-05'

CJK = re.compile(r'[\u4e00-\u9fff]')


def core_of(label: str) -> str:
    return re.sub(r'[^一-鿿]', '', re.split(r'[（(]', label)[0])


def latin_clues(label: str) -> list[str]:
    out = []
    for m in re.finditer(r'[（(]([^）)]{2,80})[）)]', label):
        t = re.sub(r'[^A-Za-z]', '', m.group(1))
        if len(t) >= 4:
            out.append(t)
    return out


def zh_run_before(text: str, pos: int, maxlen: int = 14) -> str:
    a = pos
    while a > 0 and text[a - 1] in '（( \u3000‘“「':
        a -= 1
    end = a
    while a > 0 and (CJK.match(text[a - 1]) or text[a - 1] in '·々'):
        a -= 1
    run = text[a:end][-maxlen:]
    parts = [x for x in re.split(r'[的和与在为是由成了]', run) if x]
    return (parts[-1] if parts else run).strip('·、，')


def lcs(a: str, b: str) -> str:
    m = SequenceMatcher(None, a, b).find_longest_match(0, len(a), 0, len(b))
    return a[m.a:m.a + m.size]


def best_line(core: str, clues: list[str]):
    """按（拉丁名命中, 共有字数）挑一行。"""
    best = None
    core_set = set(core)
    for path, ls in SOURCES.items():
        for i, text in enumerate(ls, 1):
            if len(text) > 1200:
                continue
            nt = re.sub(r'[^一-鿿]', '', text)
            if not nt:
                continue
            shared = len(core_set & set(nt))
            if shared < 2:
                continue
            lat = 0
            if clues:
                plat = re.sub(r'[^A-Za-z]', '', text).lower()
                lat = sum(1 for c in clues if c.lower() in plat)
            rank = (lat, shared / max(1, len(core_set)), -abs(len(text) - 160))
            if best is None or rank > best[0]:
                best = (rank, path, i, text)
    return best


def propose(label: str):
    core = core_of(label)
    clues = latin_clues(label)
    if len(core) < 2 and not clues:
        return None
    if core:
        for path, ls in SOURCES.items():
            for i, text in enumerate(ls, 1):
                if core in text:
                    return ('AUTO', path, i, core, text)
    got = best_line(core, clues)
    if not got:
        return None
    _, path, i, text = got
    if clues:
        pl = re.sub(r'[^A-Za-z]', '', text).lower()
        for c in clues:
            if c.lower() in pl:
                for m in re.finditer(r'[A-Za-z][A-Za-z .&\'’\-]{2,90}', text):
                    if c.lower() in re.sub(r'[^A-Za-z]', '', m.group(0)).lower():
                        run = zh_run_before(text, m.start())
                        if 2 <= len(run) <= 14 and run in text:
                            return ('LATIN', path, i, run, text)
    sub = lcs(core, re.sub(r'[^一-鿿]', '', text))
    if len(sub) >= 3 and sub in text:
        return ('LCS', path, i, sub, text)
    return ('NA', path, i, '', text)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--worksheet', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    ws = [json.loads(l) for l in (BATCH_DIR / a.worksheet).read_text(encoding='utf-8').splitlines() if l.strip()]
    rows, stat = [], {}
    for w in ws:
        r = propose(w['label'])
        if not r:
            stat['NONE'] = stat.get('NONE', 0) + 1
            rows.append(f"{w['candidate_id']}\tNONE\t-\t-\t{w['label']}")
            continue
        lvl, path, i, lab, text = r
        stat[lvl] = stat.get(lvl, 0) + 1
        frag = text[max(0, text.find(lab) - 40):text.find(lab) + 60] if lab else text[:110]
        rows.append(f"{w['candidate_id']}\t{lvl}\t{path.split('/')[-1]}:{i}\t{lab}\t{w['label']} || {frag.strip()}")
    (BATCH_DIR / a.out).write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
    print(f'{len(ws)} candidates -> {a.out}', stat)


if __name__ == '__main__':
    main()
