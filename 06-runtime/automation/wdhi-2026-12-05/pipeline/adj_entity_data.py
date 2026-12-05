#!/usr/bin/env python3
"""实体类（institution / place / person / family / archive / event）通用裁决器。

与 adj_al_data.py 同一分工：脚本只做机械活（选行、提引文、算依据行号、判 label 是否
逐字），语义由 Agent 决定——Agent 对每条给 label 与落地行（override），脚本按
「源文逐字」硬约束校验后才落卡；未给 override 的条目自动取 worksheet 里首个含
label 的源文行。

summary 记该实体在源文中的出现方式（同行句子片段逐字引用），不补源文未载的信息。

用法：
  python pipeline/adj_entity_data.py --type institution \
      --worksheet worksheet-AQ.jsonl --out adj-AQ.jsonl [--overrides overrides-AQ.json]
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from locate_citations import SOURCES as _CHAP  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
# 第 1—3 章放在 02-sources/full1..3，不在 2026-… 章节目录下，需补进来
SOURCES: dict[str, list[str]] = dict(_CHAP)
for _f in (ROOT / '02-sources').rglob('*.md'):
    SOURCES.setdefault(_f.relative_to(ROOT).as_posix(),
                       _f.read_text(encoding='utf-8').split('\n'))

BATCH_DIR = ROOT / '06-runtime/automation/wdhi-2026-12-05'

KIND_FIELD = {
    'institution': ('institution_kind', '其他'),
    'place': ('place_kind', '其他'),
    'event': ('event_kind', '其他'),
    'work': ('work_kind', '其他'),
}


def head_sentence(text: str, budget: int = 150) -> str:
    """取首句（到第一个句号），超 budget 时在最后一个逗号处收口并加省略号。"""
    t = text.strip()
    k = t.find('。', 30)
    seg = t[:k + 1] if k > 0 else t
    if len(seg) > budget:
        cut = seg.rfind('，', 0, budget)
        seg = seg[:cut + 1] if cut > 40 else seg[:budget]
        seg = seg.rstrip('，、； ') + '……'
    return seg.strip()


def best_sentence(text: str, label: str, budget: int = 150) -> str:
    """源文无 label 时，取与 label 字面重合最多的一句（编者概括用）。"""
    sents = [s for s in re.split(r'(?<=。)', text) if len(s.strip()) > 8]
    if not sents:
        return head_sentence(text, budget)
    pool = set(label)
    best, score = sents[0], -1
    for s in sents:
        v = len(pool & set(s))
        if v > score:
            best, score = s, v
    seg = best.strip()
    if len(seg) > budget:
        cut = seg.rfind('，', 0, budget)
        seg = seg[:cut + 1] if cut > 40 else seg[:budget]
        seg = seg.rstrip('，、； ') + '……'
    return seg


def frag_around(text: str, label: str, budget: int = 210) -> str:
    """取含 label 的句子片段；起点对齐到最近的句读，落点截到句号或 budget。"""
    i = text.find(label)
    if i < 0:
        return ''
    a = max(text.rfind(ch, 0, i) for ch in '。；!？') + 1
    if a == 0 or i - a > 40:
        # 长句：退到 label 前最近的逗号/冒号之后，避免把拉丁名或词组截断
        c = max(text.rfind(ch, a, i) for ch in '，,：')
        a = c + 1 if c >= a else max(a, i - 30)
    b = text.find('。', i + len(label))
    b = b + 1 if b > 0 else min(len(text), i + len(label) + 90)
    frag = text[a:b].strip('。；，、 ')
    if len(frag) > budget:
        frag = frag[:budget] + '…'
    return frag


def pick_line(w: dict, label: str) -> tuple[str, int] | None:
    src = w['source']
    cands: list[tuple[str, int]] = []
    for key in ('exact', 'stripped', 'wide'):
        for h in src.get(key) or []:
            cands.append((h.get('src') or src.get('src_resolved'), h['line']))
    for s, ln in cands:
        if not s or s not in SOURCES:
            continue
        lines = SOURCES[s]
        if 1 <= ln <= len(lines) and label in lines[ln - 1]:
            return s, ln
    return None



def latin_clue(label: str) -> str | None:
    """label 括注里的拉丁写法，作为在源文中定位同一实体的线索。"""
    for m in re.finditer(r'[（(]([A-Za-z][^）)]{2,70})[）)]', label):
        t = re.sub(r'[^A-Za-z]', '', m.group(1)).lower()
        if len(t) >= 4:
            return t
    return None


def zh_run_before(text: str, pos: int, maxlen: int = 14) -> str:
    """取拉丁写法前面紧邻的一段中文（同一括注所指的本土写法）。"""
    a = pos
    while a > 0 and text[a - 1] in '（( \u3000‘“「':  # 先跳过括号/空白
        a -= 1
    pos = a
    while a > 0 and (re.match(r'[\u4e00-\u9fff]', text[a - 1]) or text[a - 1] in '·々'):
        a -= 1
    run = text[a:pos][-maxlen:]
    # 去掉定语：实体名通常落在最后一个“的/和/与/在/为/由/是”之后
    parts = [x for x in re.split(r'[的和与在为是由成了]', run) if x]
    if parts:
        run = parts[-1]
    return run.strip('·、，')


def resolve_by_latin(label: str):
    """label 与源文写法不一致时，用括注拉丁名反查源文，取源文的中文写法。"""
    clue = latin_clue(label)
    if not clue:
        return None
    for path, ls in SOURCES.items():
        for i, text in enumerate(ls, 1):
            nt = re.sub(r'[^A-Za-z]', '', text).lower()
            j = nt.find(clue)
            if j < 0:
                continue
            # 回到原文找该拉丁串的起止，再取前面的中文段
            for m in re.finditer(r'[A-Za-z][A-Za-z .&\'’\-]{2,90}', text):
                if clue in re.sub(r'[^A-Za-z]', '', m.group(0)).lower():
                    run = zh_run_before(text, m.start())
                    if 2 <= len(run) <= 14 and run in text:
                        return path, i, run
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--type', required=True)
    ap.add_argument('--worksheet', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--overrides', default=None)
    ap.add_argument('--kind', default=None, help='覆盖默认 kind 值')
    ap.add_argument('--use-latin', action='store_true',
                    help='用括注拉丁名反查源文中文写法（命中率低且易错，默认关闭）')
    ap.add_argument('--label-basis', default=None,
                    help='填「编者概括」表示 label 为编者概括名、源文无专名（changeset AJ）')
    a = ap.parse_args()

    ov: dict[str, list] = {}
    if a.overrides:
        ov = json.loads((BATCH_DIR / a.overrides).read_text(encoding='utf-8'))
    ws = [json.loads(l) for l in (BATCH_DIR / a.worksheet).read_text(encoding='utf-8').splitlines() if l.strip()]
    field, default_kind = KIND_FIELD.get(a.type, (None, None))
    kind = a.kind or default_kind

    out, errs, fixed = [], [], []
    for w in ws:
        cid = w['candidate_id']
        label = w['label']
        if cid in ov:
            entry = ov[cid]
            fname, ln, olabel, _note = entry[:4]
            item_basis = entry[4] if len(entry) > 4 else a.label_basis
            # 第 6 元素可逐条指定 kind（work 队列里「图 / 其他」逐项不同）
            item_kind = entry[5] if len(entry) > 5 and entry[5] else kind
            # 第 7 元素可给附加引文行（place 队列：图注行 + 正文行并存）
            extra = entry[6] if len(entry) > 6 and isinstance(entry[6], list) else []
            # 第 8 元素可给附加卡字段（event 队列：occurred_at 必填）
            extra_fields = entry[7] if len(entry) > 7 and isinstance(entry[7], dict) else {}
            # 同名文件（full.md）在多个章节目录下重复，取该行确实含 label 的那份
            hits = [k for k in SOURCES if k.endswith('/' + fname)]
            if item_basis == '编者概括':
                # label 是编者概括名，源文不会有它；只按行号范围选文件
                src = next((k for k in hits if 1 <= ln <= len(SOURCES[k])),
                           hits[0] if hits else None)
            else:
                src = next((k for k in hits if 1 <= ln <= len(SOURCES[k]) and olabel in SOURCES[k][ln - 1]),
                           hits[0] if hits else None)
            if src is None:
                errs.append(f'{cid}: source {fname} not found')
                continue
            label = olabel
            line_no = ln
        else:
            extra = []
            extra_fields = {}
            got = pick_line(w, label)
            if not got:
                fix = resolve_by_latin(label) if a.use_latin else None
                if fix:
                    src, line_no, label = fix
                    fixed.append(f'{cid}: {w["label"]!r} -> {label!r} @ {src.split("/")[-2]}:{line_no}')
                    text = SOURCES[src][line_no - 1]
                    if label not in text:
                        errs.append(f'{cid}: latin-resolved label {label!r} not in line {line_no}')
                        continue
                else:
                    errs.append(f'{cid}: label {label!r} not verbatim in any worksheet hit')
                    continue
            else:
                src, line_no = got
        text = SOURCES[src][line_no - 1]
        basis = item_basis if cid in ov else a.label_basis
        eff_kind = item_kind if cid in ov else kind
        if label not in text and basis != '编者概括':
            errs.append(f'{cid}: label {label!r} not in {src.split("/")[-1]}:{line_no}')
            continue
        frag = frag_around(text, label) if label in text else best_sentence(text, label, 150)
        if frag:
            frag = frag.rstrip('。 ')
        prefix = (f'源文未给专名，本卡 label 取编者概括名「{label}」，'
                  if basis == '编者概括' else f'源文述及{label}，')
        extra = [x for x in (extra or []) if isinstance(x, int) and 1 <= x <= len(SOURCES[src]) and x != line_no]
        tail = (f'另见行 {", ".join(str(x) for x in extra)}。 ' if extra else '')
        summary = (f'{prefix}该处原文作：“{frag}”。 {tail}依据：行 {line_no}'
                   if frag else f'{prefix} {tail}依据：行 {line_no}')
        alt = []
        cand_label = w['label'].strip()
        if cand_label and cand_label != label:
            alt = [{'value': cand_label,
                    'script': 'zh' if re.search(r'[\u4e00-\u9fff]', cand_label) else 'en',
                    'kind': '别名'}]
        card_fields = {field: eff_kind} if field else {}
        card_fields.update(extra_fields or {})
        rec = {'candidate_id': cid, 'label': label, 'label_alt': alt or None,
               'lines': [line_no] + extra, 'unit_type': a.type, 'source': src,
               'card_fields': card_fields,
               'summary': summary,
               'reason': (f'源文无该{ a.type}专名，label 取编者概括名并按 changeset AJ 标注；'
                          f'{field or "字段"} 按 source_backed_only 取「{eff_kind}」。'
                          if basis == '编者概括' else
                          f'源文逐字载该{a.type}名，label 取源文写法；'
                          f'{field or "字段"} 按 source_backed_only 取「{eff_kind}」'
                          f'（源文未给可判定类型的字段线索，不外部补证）。')}
        if basis:
            rec['label_basis'] = basis
        if 'occurred_at' in card_fields:
            oc = card_fields['occurred_at']
            rec['reason'] += (f' occurred_at 取源文所载年份'
                              f'{oc.get("from")}—{oc.get("to")}。')
        if len(summary) > 300:
            body = summary[:285]
            cut = max(body.rfind('。'), body.rfind('”'), body.rfind('；'))
            if cut > 120:
                body = body[:cut + 1]
            rec['summary'] = body.rstrip('，、； ') + f'…… 依据：行 {line_no}'
        out.append(rec)

    (BATCH_DIR / a.out).write_text(
        '\n'.join(json.dumps(o, ensure_ascii=False) for o in out) + '\n',
        encoding='utf-8', newline='\n')
    print(f'wrote {len(out)} adjudications -> {a.out}')
    miss = sorted(w['candidate_id'] for w in ws) 
    got = {o['candidate_id'] for o in out}
    left = [c for c in miss if c not in got]
    if left:
        print(f'MISSING {len(left)}: ' + ', '.join(left))
    if fixed:
        print(f'LATIN-RESOLVED {len(fixed)}:')
        for f in fixed:
            print('  ', f)
    for e in errs[:40]:
        print('  ERR', e)
    if len(errs) > 40:
        print(f'  ... {len(errs) - 40} more')


if __name__ == '__main__':
    main()
