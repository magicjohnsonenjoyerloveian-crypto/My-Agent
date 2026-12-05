#!/usr/bin/env python3
"""AN 批写回后的定位误配修正（Agent 逐条核对源文后裁决）。

AN 批用 locate_citations.py 自动定位 144 项，其中若干条因书目行切分缺陷
（作者缩写 "F. Graeme"、"E. J."、"W. G."、"E. P." 被当书名段，或出版项被当书名）
产生了错 label；另有 3 条把不同著作误并到同一书目行。本脚本按 Agent 复核结果
重写这些卡（label / work_kind / summary / provenance 行），不新建卡、不改 unit_id。

cand-wdhi-3553 另案：源文把“美国制造系统”(American system of manufacture) 作为
制造体系术语引入，不是著作；按类型裁决删除 work 卡、改建 term 卡（trm-0596），
并同步账本 target_ref 与 decision.reason。

用法：python pipeline/fix_cards_AN.py [--dry-run]
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apply_decisions import emit_card, LEDGER, MANIFEST, PKG, ROOT, sync_counts  # noqa: E402
from adj_al_data import ctx_summary  # noqa: E402
from locate_citations import SOURCES  # noqa: E402

BATCH_DIR = ROOT / '06-runtime/automation/wdhi-2026-12-05'

BIB = ('参考文献列 {author} 的《{title}》一条书目，出版项作“{imprint}”。')

# cid -> {line, label, kind, summary, alt}
CORR: dict[str, dict] = {
    # ── 书目行切分误配：作者缩写被当成书名段 ──
    'cand-wdhi-3516': {
        'line': 873,
        'label': 'Women in the Nineteenth– Century Art World: Schools of Art and Design '
                 'for Women in London and Philadelphia',
        'kind': '其他',
        'summary': BIB.format(
            author='Chalmers, F. Graeme', title='Women in the Nineteenth– Century Art World: '
            'Schools of Art and Design for Women in London and Philadelphia',
            imprint='Westport, CT, and London: Greenwood Press, 1998 ( Contributions to the '
                    'Study of Art and Architecture 5).'),
    },
    'cand-wdhi-3557': {
        'line': 973,
        'label': 'A History of Technology, Vol 5',
        'kind': '史书',
        'summary': BIB.format(
            author='Singer, Charles, E. J. Holmyard, A. R. Hall, and Trevor I. Williams',
            title='A History of Technology, Vol 5',
            imprint='Oxford: Clarendon Press, 1958.') +
            '副题《十九世纪后期，1850—1900》在源文以括注形式紧接书名，且 OCR 作“18501900”。',
    },
    'cand-wdhi-3554': {
        'line': 967,
        'label': 'The Craftsman: An Anthology',
        'kind': '文集',
        'summary': BIB.format(
            author='Sanders, Barry, ed', title='The Craftsman: An Anthology',
            imprint='Santa Barbara and Salt Lake City: Peregrine Smith, 1978.'),
    },
    'cand-wdhi-3781': {
        'line': 364,
        'label': 'The Selling of Canada: The CPR and the Beginnings of Canadian Tourism',
        'kind': '其他',
        'summary': BIB.format(
            author='Hart, E. J',
            title='The Selling of Canada: The CPR and the Beginnings of Canadian Tourism',
            imprint='Banff: Altitude Publishing Ltd, 1983.'),
    },
    'cand-wdhi-3784': {
        'line': 370,
        'label': 'A Global Corporation; A History of the International Development of '
                 'Massey-Ferguson Limited',
        'kind': '史书',
        'summary': BIB.format(
            author='Neufeld, E. P',
            title='A Global Corporation; A History of the International Development of '
                  'Massey-Ferguson Limited',
            imprint='Toronto: University of Toronto Press, 1969.'),
    },
    'cand-wdhi-3785': {
        'line': 372,
        'label': 'The Agricultural Implement Industry in Canada: A Study of Competition',
        'kind': '其他',
        'summary': BIB.format(
            author='Phillips, W. G',
            title='The Agricultural Implement Industry in Canada: A Study of Competition',
            imprint='Toronto: University of Toronto Press, 1956.'),
    },
    'cand-wdhi-3519': {
        'line': 881,
        'label': 'History of Manufactures in the United States, Vol. 2, 1860—1893',
        'kind': '史书',
        'summary': BIB.format(
            author='Clark, Victor S',
            title='History of Manufactures in the United States, Vol. 2, 1860—1893',
            imprint='New York: McGraw-Hill Book Co., 1929.') +
            '书名在源文因“Vol. 2”中的句点被自动切分截断，本卡取完整卷次与年限。',
    },
    # ── 不同著作被并到同一书目行（原定位抓错对象）──
    'cand-wdhi-3419': {
        'line': 451,
        'label': '消费者指南',
        'kind': '图',
        'summary': '图13.17 图注作“西尔斯·罗巴克公司，《消费者指南》，1898年”，该目录是西尔斯'
                   '邮购业务的产品目录，其木刻插图见行 447 的叙述。依据：行 451',
    },
    'cand-wdhi-3531': {
        'line': 917,
        'label': '200 Years of American Graphic Art',
        'kind': '其他',
        'summary': BIB.format(
            author='Hornung, Clarence P. and Fridolf Johnson',
            title='200 Years of American Graphic Art',
            imprint='New York: George Braziller, 1976.'),
    },
    'cand-wdhi-3695': {
        'line': 200,
        'label': '澳大利亚艺术',
        'kind': '其他',
        'summary': '正文述吕西安·亨利(Lucien Henry)在作于1888年的文章《澳大利亚艺术》'
                   '(AustralianArt) 中品鉴本土植物花卉，认为它们可在澳大利亚民族装饰艺术的'
                   '创造中取代希腊罗马式范例。依据：行 200',
    },
    'cand-wdhi-3533': {
        'file': 'full13.md',
        'line': 921,
        'label': 'In Pursuit of Beauty: Americans and the Aesthetic Movement',
        'kind': '图',
        'summary': BIB.format(
            author='（该书目行无作者，为展览图录）',
            title='In Pursuit of Beauty: Americans and the Aesthetic Movement',
            imprint='New York: Metropolitan Museum of Art and Rizzoli, 1987.'),
    },
    'cand-wdhi-3560': {
        'file': 'full13.md',
        'line': 979,
        'label': 'Ten Years: Women in Design, Chicago',
        'kind': '其他',
        'summary': BIB.format(
            author='（该书目行无作者，为机构出版物）',
            title='Ten Years: Women in Design, Chicago',
            imprint='Chicago: Women in Design, 1988.'),
    },
    # ── 拉丁写法改取源文中文书名（同期同类卡的口径）──
    'cand-wdhi-3379': {'line': 392, 'label': '美国妇女的家', 'kind': '其他', 'summary': None, 'keep_old': True},
    'cand-wdhi-3425': {'line': 484, 'label': '哈珀周刊', 'kind': '其他', 'summary': None, 'keep_old': True},
    'cand-wdhi-3441': {'line': 514, 'label': '世纪', 'kind': '其他', 'summary': None, 'keep_old': True},
    'cand-wdhi-3442': {'line': 516, 'label': '世纪词典与百科全书', 'kind': '其他', 'summary': None, 'keep_old': True},
    'cand-wdhi-3452': {'line': 693, 'label': '道格拉斯月刊', 'kind': '其他', 'summary': None, 'keep_old': True},
    'cand-wdhi-3622': {'line': 73, 'label': '风景如画的加拿大', 'kind': '其他', 'summary': None, 'keep_old': True},
    'cand-wdhi-3630': {'line': 82, 'label': '加拿大新闻画报', 'kind': '其他', 'summary': None, 'keep_old': True},
    'cand-wdhi-3703': {'line': 210, 'label': '澳大利亚人', 'kind': '其他', 'summary': None, 'keep_old': True},
    'cand-wdhi-3705': {'line': 212, 'label': '墨尔本潘趣', 'kind': '其他', 'summary': None, 'keep_old': True},
    # ── 期刊论文：label 带尾逗号（源文引号内的逗号）──
    'cand-wdhi-3566': {'line': 997, 'label': 'Grand Rapids Furniture at the Time of the Centennial',
                       'kind': '其他', 'summary': None},
    'cand-wdhi-3571': {'line': 1007, 'label': 'The Furniture of Thomas Day; A Reevaluation',
                       'kind': '其他', 'summary': None},
}

# 类型改判：source 中该名称为制造体系术语，非著作
TERM_CASE = {
    'cid': 'cand-wdhi-3553',
    'unit_id': 'trm-0596',
    'label': '美国制造系统',
    'term_kind': '概念',
    'alt': {'value': 'American system of manufacture', 'script': 'en', 'kind': '外文'},
    'definition': '原文称惠特尼为步枪量产改良生产体系，这种使用通用零部件制造的方法后来被称为'
                  '“美国制造系统”(American system of manufacture)，创造该名词的政治家亨利·克莱'
                  '希望该词条包含更为广泛的意义。依据：行 544',
}


def emit_term(d: dict) -> str:
    lines = [f'unit_id: {json.dumps(d["unit_id"], ensure_ascii=False)}',
             f'label: {json.dumps(d["label"], ensure_ascii=False)}']
    if d.get('label_alt'):
        lines.append('label_alt:')
        for a in d['label_alt']:
            lines += [f'  - value: {json.dumps(a["value"], ensure_ascii=False)}',
                      f'    script: {json.dumps(a["script"], ensure_ascii=False)}',
                      f'    kind: {json.dumps(a["kind"], ensure_ascii=False)}']
    lines.append('provenance:')
    for p in d['provenance']:
        lines += [f'- citation: {json.dumps(d["source"], ensure_ascii=False)}',
                  '  locator: ' + json.dumps('行 ' + str(p['line']), ensure_ascii=False),
                  f'  quote: {json.dumps(p["quote"], ensure_ascii=False)}',
                  '  paraphrase: null']
    lines += [f'term_kind: {json.dumps(d["card_fields"]["term_kind"], ensure_ascii=False)}',
              f'definition: {json.dumps(d["card_fields"]["definition"], ensure_ascii=False)}',
              'version: 1', 'evidence_status: 二次']
    return '\n'.join(lines) + '\n'


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    dec = {json.loads(l)['candidate_id']: json.loads(l) for l in
           (BATCH_DIR / 'decisions-AN.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
    rows = [json.loads(l) for l in LEDGER.read_text(encoding='utf-8').splitlines() if l.strip()]
    by_id = {r['candidate_id']: r for r in rows}

    changed = 0
    for cid, c in CORR.items():
        d = dec[cid]
        if c.get('file'):
            d['source'] = next(k for k in SOURCES if k.endswith('/' + c['file']))
        text = SOURCES[d['source']][c['line'] - 1]
        assert c['label'] in text, f'{cid}: label {c["label"]!r} not in line {c["line"]}'
        old = d['label']
        d['label'] = c['label']
        d['card_fields']['work_kind'] = c['kind']
        d['provenance'] = [{'line': c['line'], 'quote': text}]
        s = c['summary'] or ctx_summary(text, c['label'])
        s = s.rstrip()
        if not re.search(r'依据：\s*行\s*\d+\s*$', s):
            s = s.rstrip('。 ') + f'。依据：行 {c["line"]}'
        d['summary'] = s
        if c['label'] != old and d.get('label_alt') and c.get('keep_old'):
            # 旧 label 保留进 label_alt，不丢候选原写法
            vals = {x['value'] for x in d['label_alt']}
            if old not in vals:
                script = 'zh' if re.search(r'[\u4e00-\u9fff]', old) else 'en'
                d['label_alt'].append({'value': old, 'script': script, 'kind': '异写'})
        assert len(d['summary']) <= 300, f'{cid}: summary {len(d["summary"])} chars'
        target = ROOT / '04-knowledge' / 'works' / f'{d["unit_id"]}.yaml'
        print(f'{cid} {d["unit_id"]} {old!r} -> {c["label"]!r} (行 {c["line"]})')
        if not a.dry_run:
            target.write_text(emit_card(d), encoding='utf-8', newline='\n')
        changed += 1

    # 3553：work -> term
    cid = TERM_CASE['cid']
    d = dec[cid]
    src = d['source']
    text = SOURCES[src][544 - 1]
    assert TERM_CASE['label'] in text
    old_work = ROOT / '04-knowledge' / 'works' / f'{d["unit_id"]}.yaml'
    term = {'unit_id': TERM_CASE['unit_id'], 'label': TERM_CASE['label'],
            'label_alt': [TERM_CASE['alt']], 'source': src,
            'provenance': [{'line': 544, 'quote': text}],
            'card_fields': {'term_kind': TERM_CASE['term_kind'],
                            'definition': TERM_CASE['definition']}}
    print(f'{cid} {d["unit_id"]} (work) -> {TERM_CASE["unit_id"]} (term) 行 544')
    if not a.dry_run:
        old_work.unlink(missing_ok=True)
        (ROOT / '04-knowledge/terms').mkdir(parents=True, exist_ok=True)
        (ROOT / '04-knowledge/terms' / f'{TERM_CASE["unit_id"]}.yaml').write_text(
            emit_term(term), encoding='utf-8', newline='\n')
        r = by_id[cid]
        r['target_ref'] = f'04-knowledge/terms/{TERM_CASE["unit_id"]}.yaml'
        r['decision']['reason'] = ('源文把“美国制造系统”(American system of manufacture) 作为'
                                  '通用零部件制造方法的名称引入，是同名术语而非著作/出版事件；'
                                  '不满足 work 的著作对象边界，按 term 建卡（term_kind 概念），'
                                  'definition 记惠特尼生产体系与亨利·克莱命名一事。')
        LEDGER.write_text('\n'.join(json.dumps(x, ensure_ascii=False) for x in rows) + '\n',
                          encoding='utf-8', newline='\n')
        sync_counts(rows, json.loads(MANIFEST.read_text(encoding='utf-8')))
    print(f'changed {changed} work cards + 1 type re-adjudication')


if __name__ == '__main__':
    main()
