#!/usr/bin/env python3
"""AL 批（publication → work，首批 120 项）裁决数据 -> adj-AL.jsonl

候选类型是 publication，但按契约 §6.8 FRBR 边界，被本书书目/综述引用的是**著作**
本身，不是出版事件；且 publication 必填 work_ref/medium 在此无据可填。故依 Batch I
口径裁决为 work（work_kind 必填、叙述出口 summary）。

label 取源文逐字书名（work 类型 label ⊆ quote 是硬约束），中文或拉丁写法以源文为
准；候选原译名收进 label_alt（script zh，kind 别名）。
"""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from locate_citations import SOURCES, build_summary  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
BATCH_DIR = ROOT / '06-runtime/automation/wdhi-2026-12-05'

# 定位脚本未命中或书名切分不满意者，由 Agent 逐条裁决后落到这里：
# cid -> (源文文件名, 行号, label, 备注或 None)
OVERRIDE: dict[str, tuple[str, int, str, str | None]] = {
    'cand-wdhi-2034': ('full8.md', 696, 'Information Design Journal',
                       '与 cand-wdhi-2033 同条书目，本卡只记刊载期刊名。'),
    'cand-wdhi-2040': ('full9.md', 11, 'Punch',
                       '源文作“英国幽默杂志《Punch》”，书名即刊物名，不补副题。'),
    'cand-wdhi-2096': ('full9.md', 98, '阿尔汉布拉宫的平面、立面、截面与细节',
                       '候选作“阿尔罕布拉宫…剖面”，源文作“阿尔汉布拉宫…截面”，从源文。'),
    'cand-wdhi-2137': ('full9.md', 175, '十九世纪工业艺术',
                       '源文作《十九世纪工业艺术》(The Industrial Art ofthe Nineteenth Century)，'
                       '候选作“十九世纪的工业艺术”，从源文。'),
    'cand-wdhi-2201': ('full9.md', 316, 'The South Kensington Museum: The Building of the House of Henry Cole',
                       '章节类书目：Purbrick 撰，收入 Pointon 编 Art Apart（1994）。'),
    'cand-wdhi-2203': ('full9.md', 320, "London's Female School of Design, 1842—1857",
                       '该条书目跨 318—322 行（Fanny McIan and / London’s Female School of Design, '
                       '1842—1857: / ‘My Lords and Gentlemen…’?），作者 F. Graeme Chalmers；'
                       '单行 quote 只能取标题主体一段，跨行关系记入 UNC。'),
    'cand-wdhi-2204': ('full9.md', 322, "Woman's Art Journal",
                       '与 cand-wdhi-2203 同条书目，本卡只记刊载期刊与卷期。'),
    'cand-wdhi-2329': ('full10.md', 163, '亚瑟王之死',
                       '源文作《亚瑟王之死》(Le Morte d\'Arthur)，1893 年丹特委托、比亚兹莱插图。'),
    'cand-wdhi-2398': ('full10.md', 247, '潘',
                       '源文作“德国的《潘》(Pan)”，候选括注 Pan 作为 label_alt。'),
    'cand-wdhi-2416': ('full10.md', 269, '杰弗雷·乔叟作品集',
                       '源文作《杰弗雷·乔叟作品集》(The Works of Geofrey Chaucer)，'
                       '候选作“乔叟作品集（凯尔姆斯科特版，1896）”，从源文。'),
    'cand-wdhi-2432': ('full10.md', 292, '丹弗圣经',
                       '源文作“五卷本《丹弗圣经》（Doves …”，候选作“多夫斯圣经”，从源文；行末缺文。'),
    'cand-wdhi-2458': ('full17.md', 124, '英国之家',
                       '源文作《英国之家》(Das Englische Haus)，1904 年三册；'
                       '候选作“英国的房子”，从源文。'),
    # 定位到拉丁写法、但源文同一段已有中文书名者，改取中文（更利检索）
    'cand-wdhi-2013': ('full8.md', 612, '短期印刷品', '源文同段有中文书名《短期印刷品》，取中文。'),
    'cand-wdhi-2018': ('full8.md', 612, '十九世纪花体字', '源文同段有中文书名《十九世纪花体字》，取中文。'),
    'cand-wdhi-2095': ('full9.md', 98, '装饰法则',
                       '源文作《装饰法则》(TheGrammar of Ornament)，1856 年；取中文书名。'),
    'cand-wdhi-2010': ('full12.md', 528, '俄罗斯设计与美术，1750—1917',
                       '源文两处并列：正文作《俄罗斯设计与美术，1750—1917》，书目作 '
                       'Russian Design and the Fine Arts, 1750—1917（1991）；取正文中文写法。'),
    'cand-wdhi-2016': ('full8.md', 666, 'Advertising in Britain: A History',
                       '正文另有一处作《英国广告史》，书目行作英文书名，取英文书目行。'),
    'cand-wdhi-2027': ('full8.md', 640, 'The Story of Craft',
                       '书目行标题在“The Story of Craft: The Craftsman\'s Role in”处换行截断，'
                       'label 取未截断部分，截断关系记入 UNC。'),
    'cand-wdhi-2029': ('full8.md', 674, 'Peter the Great',
                       '正文另见“1689 年彼得大帝”叙述，本卡只记书目所载著作。'),
    'cand-wdhi-2135': ('full9.md', 169, '便士杂志',
                       '源文作《便士杂志》(Penny Magazine)，1832—1846 年刊行。'),
    'cand-wdhi-2173': ('full9.md', 264, 'The Crystal Palace Exhibition: Illustrated Catalogue',
                       '1970 年 Dover 重印本，附 John Gloag 新导言。'),
    'cand-wdhi-2180': ('full9.md', 276, 'History of Industrial Design, Vol. 2',
                       '副题 1851—1918, The Great Emporium of the World，Milan: Electa, 1990。'),
    'cand-wdhi-2182': ('full16.md', 255, 'Industry and Empire: From 1750 to the Present Day',
                       'Hobsbawm 著，Penguin, 1968；第9章书目同条，取第16章书目行。'),
    'cand-wdhi-2196': ('full9.md', 252, '普金',
                       '源文作《普金》（Pugin），Phoebe Stanton 著；取中文书名。'),
    'cand-wdhi-2466': ('full10.md', 345, 'Ruskin',
                       'Quentin Bell 著，1978（原版 1963）；与《艺术学院的过去与现在》为不同著作。'),
    'cand-wdhi-2470': ('full10.md', 349, 'Aubrey Beardsley',
                       'Calloway 著，London: V&A Publications, 1998。'),
    'cand-wdhi-2479': ('full10.md', 355, 'Nineteenth Century Design: From Pugin to Mackintosh',
                       'Gere 与 Whiteway 著，1993。'),
    'cand-wdhi-2480': ('full10.md', 357, 'Art, Furniture and Artistic Conservatories',
                       'Godwin 著，Garland, 1978。'),
    'cand-wdhi-2483': ('full10.md', 361, 'The Arts & Crafts Movement in Europe and America: Design for the Modern World',
                       'Kaplan 编，Thames and Hudson, 2004。'),
    'cand-wdhi-2490': ('full10.md', 365, 'Utopian Craftsmen',
                       '书目行在“Utopian Craftsmen: The”处换行截断，label 取未截断部分，记 UNC。'),
    'cand-wdhi-2498': ('full10.md', 377, 'Political Writings of William Morris',
                       'Morton 编，International Publishers, 1973。'),
    'cand-wdhi-2501': ('full10.md', 381, 'William Morris',
                       'Parry 编，Harry N. Abrams, 1996；与 Morton 编《政治著作选》为不同著作。'),
    'cand-wdhi-2510': ('full10.md', 393, 'Walter Crane',
                       'Spencer 著，Macmillan, 1975。'),
    'cand-wdhi-2499': ('full10.md', 379, 'The Arts and Crafts Movement: A Study of Its Sources, Ideals, and Influence on Design Theory',
                       'Naylor 著，MIT Press, 1971。'),
    'cand-wdhi-2472': ('full10.md', 351, 'C.R. Ashbee: Architect Designer & Romantic Socialist',
                       '源文书目作 C.R. Ashbee: Architect Designer & Romantic Socialist（Crawford, 1985）。'),
}

# work_kind 判定：源文类型线索 → 枚举（史书/文集/方志/谱牒/碑铭/图/其他）
TU_KW = ('图录', '图集', '图解目录', 'catalogue', 'Catalogue', 'Illustrated Catalogue')
WJ_KW = ('文集', '演讲集', 'Essays', 'essays', 'Lectures', 'Selected Essays', 'Selections',
         'Studies in', 'Collected')
SH_KW = ('史', 'History', 'history', 'A History')


def kind_of(title: str, label: str) -> str:
    s = f'{title} {label}'
    if any(k in s for k in TU_KW):
        return '图'
    if any(k in s for k in WJ_KW):
        return '文集'
    if any(k in s for k in SH_KW):
        return '史书'
    return '其他'


def ctx_summary(text: str, title: str) -> str:
    """取书名所在的句子片段作上下文；片段起点对齐到最近的标点或书名本身。"""
    i = text.find(title)
    if i < 0:
        return f'文献综述述及《{title}》。'
    a = max(text.rfind(ch, 0, i) for ch in '。；：，、') + 1
    if a == 0 or i - a > 60:
        a = max(0, i - 30)
        # 起点若仍落在拉丁残句里，直接对齐到书名
        if not re.search(r'[\u4e00-\u9fff《]', text[a:i]):
            a = i
    b = text.find('。', i + len(title))
    b = b + 1 if b > 0 else min(len(text), i + len(title) + 60)
    frag = text[a:b].strip().strip('。；，、')
    frag = re.sub(r'^[^\u4e00-\u9fff《]+', '', frag)  # 去掉句首的拉丁残片
    if len(frag) > 120:
        frag = frag[:120] + '…'
    return f'文献综述述及《{title}》，该处原文作：“{frag}”。'


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--worksheet', default='worksheet-AL.jsonl')
    ap.add_argument('--draft', default='loc-AL.jsonl')
    ap.add_argument('--out', default='adj-AL.jsonl')
    ap.add_argument('--overrides', default=None, help='JSON: {cid: [file, line, label, note]}')
    a = ap.parse_args()
    global OVERRIDE
    if a.overrides:
        raw = json.loads((BATCH_DIR / a.overrides).read_text(encoding='utf-8'))
        OVERRIDE = {k: tuple(v) for k, v in raw.items()}
    WS = BATCH_DIR / a.worksheet
    DRAFT = BATCH_DIR / a.draft
    OUT = BATCH_DIR / a.out
    ws = {json.loads(l)['candidate_id']: json.loads(l)
          for l in WS.read_text(encoding='utf-8').splitlines() if l.strip()}
    draft = {json.loads(l)['cid']: json.loads(l)
             for l in DRAFT.read_text(encoding='utf-8').splitlines() if l.strip()}
    out, errs = [], []
    for cid, w in ws.items():
        d = draft.get(cid)
        if cid in OVERRIDE:
            fname, ln, label, note = OVERRIDE[cid]
            hits = [p for p in SOURCES if p.endswith('/' + fname)]
            src = next((p for p in hits if 1 <= ln <= len(SOURCES[p]) and label in SOURCES[p][ln - 1]),
                       hits[0] if hits else None)
            if src is None:
                errs.append(f'{cid}: source file {fname} not found')
                continue
            text = SOURCES[src][ln - 1]
            if label not in text:
                errs.append(f'{cid}: override label {label!r} not in line {ln}')
                continue
            summary = ctx_summary(text, label)
            extra = note or ''
            kind = kind_of(label, '')
        elif d is None:
            errs.append(f'{cid}: no draft and no override')
            continue
        else:
            extra = ''
            src, ln, label = d['src'], d['line'], d['title']
            text = SOURCES[src][ln - 1]
            if label not in text:
                errs.append(f'{cid}: draft label {label!r} not in line {ln}')
                continue
            summary = d['summary_draft'] if d['field'] == 'cite' else ctx_summary(text, label)
            kind = kind_of(label, d['label'])
        summary = summary.rstrip()
        if not re.search(r'依据：\s*行\s*\d+\s*$', summary):
            summary = summary.rstrip('。 ') + f'。 依据：行 {ln}'
        alt = []
        cand_label = (d['label'] if d else w.get('label', '')).strip()
        if cand_label and cand_label != label:
            script = 'zh' if re.search(r'[\u4e00-\u9fff]', cand_label) else 'en'
            alt = [{'value': cand_label, 'script': script, 'kind': '别名'}]
        out.append({
            'candidate_id': cid, 'label': label, 'label_alt': alt or None,
            'lines': [ln], 'unit_type': 'work', 'source': src,
            'card_fields': {'work_kind': kind}, 'summary': summary,
            'reason': f'书目条目按 §6.8 FRBR 边界裁决为著作：源文以书名形式引用，'
                      f'work_kind 取「{kind}」，label 取源文逐字书名；不建 publication '
                      f'（work_ref/medium 于此无据）。' + extra,
        })
    OUT.write_text('\n'.join(json.dumps(o, ensure_ascii=False) for o in out) + '\n',
                   encoding='utf-8', newline='\n')
    print(f'wrote {len(out)} adjudications -> {OUT.name}')
    kinds = {}
    for o in out:
        kinds[o['card_fields']['work_kind']] = kinds.get(o['card_fields']['work_kind'], 0) + 1
    print('work_kind:', kinds)
    missing = sorted(set(ws) - {o['candidate_id'] for o in out})
    if missing:
        print(f'MISSING {len(missing)}: ' + ', '.join(missing))
    for e in errs:
        print('  ERR', e)


if __name__ == '__main__':
    main()
