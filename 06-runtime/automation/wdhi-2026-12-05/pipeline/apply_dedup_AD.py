"""A/D 类重复卡合并：核验 → 合并计划 → 执行（--apply）

合并动作（仅这三类，不改 summary）：
1. 撤回卡 provenance 条目并入保留卡（按 locator+quote 去重）
2. 撤回卡 label_alt 并入保留卡（按 value 去重）
3. 撤回卡移入 backup-dup-2026-12-07/ 后删除
4. 来源包账本改 duplicate_skipped，重算 manifest/summary/output_hashes
"""

import argparse
import hashlib
import json
import re
import shutil
from collections import Counter
from pathlib import Path

ROOT = Path(r'E:/1.知识蒸馏系统/My-Agent')
KB = ROOT / '04-knowledge'
BK = ROOT / '06-runtime/automation/wdhi-2026-12-05/backup-dup-2026-12-07'
REPORT = ROOT / '06-runtime/automation/wdhi-2026-12-05/dedup-A-D-2026-12-07.md'
PLAN = ROOT / '06-runtime/automation/wdhi-2026-12-05/pipeline/dedup-plan-AD.json'

# (类别, 说明/外文名, 保留 uid, [撤回 uid, ...])
PAIRS = [
    # ===== A 类：同 label + 同类型 + 同一实体 =====
    ('A', '赫伯特·乔治·威尔斯', 'per-0081', ['per-1148']),
    ('A', '亨利·福特', 'per-0195', ['per-1759']),
    ('A', '约瑟夫·霍夫曼', 'per-0540', ['per-1391']),
    ('A', '恩斯特·吉姆森', 'per-0568', ['per-1515']),
    ('A', '爱德华·约翰斯顿', 'per-0600', ['per-1611']),
    ('A', '温迪·卡普兰', 'per-0613', ['per-1636']),
    ('A', '保罗·格林哈尔希', 'per-0638', ['per-1553']),
    ('A', '查尔斯·波德莱尔', 'per-0770', ['per-1047']),
    ('A', '布鲁诺·保罗', 'per-0815', ['per-1439']),
    ('A', '汉斯·阿尔普', 'per-0823', ['per-1376']),
    ('A', '谢尔盖·佳吉列夫', 'per-0832', ['per-1105']),
    ('A', '埃托雷·布加蒂', 'per-1417', ['per-0996']),
    ('A', '卢西恩·伯恩哈德', 'per-1005', ['per-1170']),
    ('A', '汉斯·鲁迪·尔特', 'per-1006', ['per-1171']),
    ('A', '路德维希·霍尔维恩', 'per-1009', ['per-1174']),
    ('A', '保罗·艾里布', 'per-1018', ['per-1373']),
    ('A', '罗杰·弗莱', 'per-1022', ['per-1121']),
    ('A', '约翰·哈索尔', 'per-1024', ['per-1630']),
    ('A', '阿希尔·莫萨恩', 'per-1029', ['per-1178']),
    ('A', '查尔斯·丹吉布森', 'per-1039', ['per-1159']),
    ('A', '罗伯特·德劳内', 'per-1074', ['per-1397']),
    ('A', '布莱斯·桑德拉尔', 'per-1075', ['per-1398']),
    ('A', '阿道夫·迈耶', 'per-1202', ['per-1576']),
    ('A', '克里斯汀·戴尔', 'per-1267', ['per-1566']),
    ('A', '夏洛特·贝里安', 'per-1401', ['per-1543']),
    ('A', '马丁工作室', 'ins-0293', ['ins-0402']),
    ('A', '美国制造系统', 'trm-0348', ['trm-0596']),
    ('A', '四足动物通史', 'wrk-0149', ['wrk-0450']),
    ('A', 'Signs of the Times', 'wrk-0228', ['wrk-0303']),
    ('A', 'UntoThisLast', 'wrk-0233', ['wrk-0295']),
    ('A', 'William Morris', 'wrk-0308', ['wrk-0291']),
    ('A', 'Arts and CraftsEssays', 'wrk-0304', ['wrk-0305']),
    ('A', 'W. A. S. Benson, Machinery…', 'wrk-0306', ['wrk-0307']),
    ('A', '黎明', 'wrk-0338', ['wrk-0758']),
    ('A', 'Art Nouveau and Art Deco Lighting', 'wrk-0386', ['wrk-0387']),
    ('A', 'Ruskin and the Art-Workmen…', 'wrk-0564', ['wrk-0608']),
    ('A', 'SemanaIlustrada', 'wrk-0619', ['wrk-0621']),
    ('A', 'Maria Montessori: Her Life and Work', 'wrk-0741', ['wrk-0742']),
    ('A', 'The House of Krupp…', 'wrk-0829', ['wrk-0837']),

    # ===== D 类：异名 + 同一实体 =====
    ('D', 'Alexander Rodchenko', 'per-1183', ['per-1356', 'per-1774']),
    ('D', 'Amédée Ozenfant', 'per-1378', ['per-1854']),
    ('D', 'Catherine Beecher', 'per-1276', ['per-1746']),
    ('D', 'E. McKnight Kauffer', 'per-1026', ['per-1510', 'per-1867']),
    ('D', 'El Lissitzky', 'per-1187', ['per-1219']),
    ('D', 'Erté', 'per-1459', ['per-1902']),
    ('D', 'Ghislaine Wood', 'per-1658', ['per-1962']),
    ('D', 'Grete Schütte-Lihotzky', 'per-1275', ['per-1748']),
    ('D', 'Herbert Bayer', 'per-1242', ['per-1575', 'per-1865']),
    ('D', 'Hin Bredendieck', 'per-1261', ['per-1818']),
    ('D', 'Imre Reiner', 'per-1313', ['per-1876']),
    ('D', 'J.J.P. Oud', 'per-1725', ['per-1286']),
    ('D', 'Kazimir Malevich', 'per-1186', ['per-1255', 'per-1110']),
    ('D', 'Kenneth Day', 'per-1963', ['per-1671']),
    ('D', 'Leo Marfurt', 'per-1597', ['per-1807']),
    ('D', 'Max Burchartz', 'per-1775', ['per-1315']),
    ('D', 'Paul Colin', 'per-1406', ['per-1626']),
    ('D', 'Pierre Jeanneret', 'per-1542', ['per-1402']),
    ('D', 'Rudolf Koch', 'per-0239', ['per-1309', 'per-1614']),
    ('D', 'Sonia Delaunay', 'per-1396', ['per-1744']),
    ('D', 'Sophie Taeuber-Arp', 'per-1377', ['per-1844']),
    ('D', 'Victor Bourgeois', 'per-1284', ['per-1795']),
    ('D', 'Walter Dexel', 'per-1277', ['per-1866']),
    ('D', 'CIAM', 'ins-0415', ['ins-0463']),
    ('D', 'Bon Marché', 'ins-0123', ['ins-0452']),
    ('D', 'La Maison Moderne', 'ins-0174', ['ins-0408']),
    ('D', 'Malik Verlag', 'ins-0337', ['ins-0620']),
    ('D', 'Michelin', 'ins-0288', ['ins-0423']),
    ('D', 'About Two Squares', 'wrk-1048', ['wrk-1102']),
    ('D', 'History of Industrial Design', 'wrk-1190', ['wrk-1418']),
    ('D', 'Modernism in Design', 'wrk-1299', ['wrk-1420']),
    ('D', 'Étude sur le mouvement d’art décoratif', 'wrk-0702', ['wrk-1379']),
    ('D', "Wren's City Churches", 'wrk-0239', ['wrk-0885']),
    ('D', 'Daily Herald', 'wrk-1246', ['wrk-1262']),
    ('D', 'Flying Scotsman', 'wrk-1237', ['wrk-1376']),
    ('D', 'Bubbles（米莱斯）', 'wrk-0875', ['wrk-1238']),
    ('D', 'Red House', 'ach-0027', ['ach-0095']),
    ('D', 'Hill House', 'ach-0046', ['ach-0097']),
    # 注：ach-0033（1878 机器画廊）与 ach-0035（1889 机械馆，Dutert & Contamin）经回源确认为
    # 两届世博会的两座不同建筑，不属于重复，已从本清单剔除。
    ('D', 'Neue Sachlichkeit', 'trm-0605', ['trm-0626']),
    ('D', 'New Typography', 'trm-0639', ['trm-0640']),
]

# label_alt 人工裁决：keep_drop = 保留卡上的错误别名（删）；skip = 撤回卡不该并入的别名（不并）；
# add = 需要补的正确别名
ALT_PLAN = {
    'wrk-0304': {'keep_drop': ['印刷（Printing，Morris与Walker）'],
                 'add': ['艺术与手工艺论文集（Arts and Crafts Essays）']},
    'wrk-0564': {'keep_drop': ['Encyclopedia Canadiana（1970所列版本）']},
    'wrk-0741': {'keep_drop': ['The Discovery of the Child（Maria Montessori）']},
    'wrk-0308': {'keep_drop': ['威廉·莫里斯研究期刊（Journal of William Morris Studies）']},
    'wrk-0338': {'skip': ['《黎明》（Der Anbruch）']},
    'wrk-0386': {'skip': ['Art Nouveau Furniture（Duncan，1982）']},
    'wrk-0619': {'skip': ['新图画周刊（Nova Semana Ilustrada，1881）']},
    'wrk-0239': {'skip': ["Wren's City Churches扉页设计（1883）"]},
    'wrk-1190': {'skip': ['《工业设计史19191990：设计至上》', 'History of Industrial Design 1919—1990'],
                 'add': ['History of Industrial Design, 1919—1990: The Dominion of Design']},
    'wrk-0233': {'skip': ['Unto This Last and Other Writings（1985选集）']},
    'wrk-0702': {'skip': ['Étude sur le mouvement d’art décoratif en Allemagne']},
    'wrk-0306': {'skip': ['装饰与宣传艺术杂志（The Journal of Decorative and Propaganda Arts）']},
    'wrk-0228': {'skip': ['卡莱尔精选文章与片段']},
    'wrk-0829': {'skip': ['Batty, The House of Krupp']},
}

DIRS = ['persons', 'works', 'institutions', 'terms', 'events', 'places',
        'architectures', 'polities', 'families', 'procedures', 'other-pool']

TOPKEY = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*:')


def index():
    m = {}
    for d in DIRS:
        p = KB / d
        if not p.exists():
            continue
        for f in p.glob('*.yaml'):
            m[f.stem] = f
    return m


def blocks(lines):
    out = []
    cur = None
    for l in lines:
        if TOPKEY.match(l):
            if cur is not None:
                out.append(cur)
            cur = [l]
        else:
            if cur is None:
                cur = [l]
            else:
                cur.append(l)
    if cur is not None:
        out.append(cur)
    return out


def split_entries(block):
    """block[0] 是 key 行；按 '-\s' 起点切条目，返回 [(indent, lines)]"""
    body = block[1:]
    out, cur, ind = [], None, 0
    for l in body:
        m = re.match(r'^(\s*)-\s', l)
        if m:
            if cur:
                out.append((ind, cur))
            ind = len(m.group(1))
            cur = [l]
        elif cur is not None:
            cur.append(l)
    if cur:
        out.append((ind, cur))
    return out


def reindent(entries, target):
    out = []
    for ind, ls in entries:
        for l in ls:
            if l.strip() == '':
                out.append(l)
            elif ind:
                out.append(l[ind:].rjust(len(l) - ind + target) if l.startswith(' ' * ind) else ' ' * target + l.lstrip())
            else:
                out.append(' ' * target + l)
    return out


def ent_key(ls):
    loc = quo = None
    for l in ls:
        t = l.strip()
        if t.startswith('locator:'):
            loc = t[8:].strip()
        elif t.startswith('quote:'):
            quo = t[6:].strip()[:60]
    return (loc, quo)


def alt_values(entries):
    vals = []
    for ind, ls in entries:
        for l in ls:
            t = l.strip()
            if t.startswith('- value:'):
                vals.append(t.split(':', 1)[1].strip().strip('"'))
    return vals


def value_of(ls):
    for l in ls:
        t = l.strip()
        if t.startswith('- value:'):
            return t.split(':', 1)[1].strip().strip('"')
    return None


def merge(keep_text, drop_texts, kuid=None, utype=''):
    lines = keep_text.splitlines()
    bs = blocks(lines)
    keys = [b[0].split(':', 1)[0] for b in bs]
    plan = ALT_PLAN.get(kuid, {})
    bad = set(plan.get('keep_drop', [])) | set(plan.get('skip', []))
    notes = []

    # --- provenance ---
    pi = keys.index('provenance')
    pb = bs[pi]
    pent = split_entries(pb)
    tgt = pent[0][0] if pent else 0
    have = {ent_key(ls) for _, ls in pent}
    added = 0
    for dt in drop_texts:
        db = blocks(dt.splitlines())
        dk = [x[0].split(':', 1)[0] for x in db]
        if 'provenance' not in dk:
            continue
        for ind, ls in split_entries(db[dk.index('provenance')]):
            k = ent_key(ls)
            if k in have:
                continue
            have.add(k)
            pent.append((tgt, reindent([(ind, ls)], tgt)))
            added += 1
    bs[pi] = [pb[0]] + reindent(pent, tgt)

    # --- label_alt（合并 + 人工裁决）---
    ai = keys.index('label_alt') if 'label_alt' in keys else None
    items = []
    if ai is not None:
        for ind, ls in split_entries(bs[ai]):
            items.append([value_of(ls), ls, ind])
    drops = []
    for dt in drop_texts:
        db = blocks(dt.splitlines())
        dk = [x[0].split(':', 1)[0] for x in db]
        if 'label_alt' in dk:
            for ind, ls in split_entries(db[dk.index('label_alt')]):
                drops.append([value_of(ls), ls, ind])
    items = [x for x in items if x[0] not in bad]
    havev = {x[0] for x in items if x[0]}
    for v, ls, ind in drops:
        if not v or v in bad or v in havev:
            continue
        havev.add(v)
        items.append([v, ls, ind])
    for v in plan.get('add', []):
        if v in havev:
            continue
        havev.add(v)
        items.append([v, None, None])
    if items:
        atgt = next((x[2] for x in items if x[2] is not None), 2)
        blk = ['label_alt:']
        for v, ls, ind in items:
            if ls is not None:
                blk += reindent([(ind if ind is not None else atgt, ls)], atgt)
            else:
                blk += [' ' * atgt + f'- value: {json.dumps(v, ensure_ascii=False)}',
                        ' ' * atgt + '  script: "zh"',
                        ' ' * atgt + '  kind: "别名"']
        if ai is not None:
            bs[ai] = blk
        else:
            bs.insert(keys.index('label') + 1, blk)

    # --- summary / definition 继承（保留卡为空时）---
    tkey = 'definition' if utype == 'term' else 'summary'
    keys = [b[0].split(':', 1)[0] for b in bs]
    cur = ''
    if tkey in keys:
        cur = bs[keys.index(tkey)][0].split(':', 1)[1].strip().strip('"')
    if not cur:
        for dt in drop_texts:
            db = blocks(dt.splitlines())
            dk = [x[0].split(':', 1)[0] for x in db]
            if tkey in dk:
                v = db[dk.index(tkey)][0].split(':', 1)[1].strip().strip('"')
                if v:
                    newl = [f'{tkey}: {json.dumps(v, ensure_ascii=False)}']
                    if tkey in keys:
                        bs[keys.index(tkey)] = newl
                    else:
                        vi = keys.index('version') if 'version' in keys else len(bs)
                        bs.insert(vi, newl)
                    notes.append(f'{tkey} 继承自撤回卡')
                    break

    out = []
    for b in bs:
        out += b
    return '\n'.join(out) + '\n', added, notes


def parse(f_or_text):
    txt = f_or_text if isinstance(f_or_text, str) else f_or_text.read_text(encoding='utf-8')
    d = {'label': '', 'alts': [], 'summary': '', 'definition': '', 'locator': '', 'citation': ''}
    cur = None
    for line in txt.splitlines():
        t = line.strip()
        if t.startswith('label:'):
            d['label'] = t[6:].strip().strip('"')
        elif t.startswith('label_alt:'):
            cur = 'alt'
        elif cur == 'alt' and t.startswith('- value:'):
            d['alts'].append(t.split(':', 1)[1].strip().strip('"'))
        elif t.startswith('summary:'):
            d['summary'] = t[8:].strip().strip('"')
            cur = None
        elif t.startswith('definition:'):
            d['definition'] = t[11:].strip().strip('"')
            cur = None
        elif t.startswith('locator:') or t.startswith('- locator:'):
            d['locator'] = t.split(':', 1)[1].strip().strip('"')
        elif t.startswith('citation:') or t.startswith('- citation:'):
            d['citation'] = t.split(':', 1)[1].strip().strip('"')
        elif line and not line.startswith(' '):
            cur = None
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()

    idx = index()
    errs, plan = [], []
    for kind, name, keep, drops in PAIRS:
        if keep not in idx:
            errs.append(f'保留卡缺失 {keep} ({name})')
            continue
        kdir = idx[keep].parent.name
        for d in drops:
            if d not in idx:
                errs.append(f'撤回卡缺失 {d} ({name})')
                continue
            if idx[d].parent.name != kdir:
                errs.append(f'类型不符 {d} 在 {idx[d].parent.name}，保留卡在 {kdir}')
        if all(d in idx for d in drops):
            plan.append((kind, name, keep, [d for d in drops if d in idx]))

    drops_all = [d for _, _, _, ds in plan for d in ds]
    dupd = [k for k, v in Counter(drops_all).items() if v > 1]
    if dupd:
        errs.append(f'撤回 uid 重复: {dupd}')
    if errs:
        print('核验失败：')
        for e in errs:
            print('  ', e)
        return

    rows, merges = [], []
    for kind, name, keep, drops in plan:
        kp = idx[keep]
        kd = parse(kp)
        texts = [(d, idx[d].read_text(encoding='utf-8')) for d in drops]
        ktext = kp.read_text(encoding='utf-8')
        new, n_prov, notes = merge(ktext, [t for _, t in texts], keep, kp.parent.name)
        nd = parse(new)
        merges.append({'keep': keep, 'dir': kp.parent.name, 'new_text': new,
                       'prov_added': n_prov, 'alt_before': kd['alts'], 'alt_after': nd['alts'],
                       'notes': notes,
                       'sum_before': kd['summary'] or kd['definition'],
                       'sum_after': nd['summary'] or nd['definition']})
        for d, t in texts:
            pd = parse(t)
            rows.append({'kind': kind, 'name': name, 'keep': keep, 'drop': d,
                         'dir': kp.parent.name,
                         'keep_label': kd['label'], 'drop_label': pd['label'],
                         'keep_src': f"{kd['citation']} {kd['locator']}",
                         'drop_src': f"{pd['citation']} {pd['locator']}",
                         'keep_sum': kd['summary'] or kd['definition'],
                         'drop_sum': pd['summary'] or pd['definition'],
                         'prov_added': n_prov})

    by_kind = Counter(r['kind'] for r in rows)
    by_dir = Counter(r['dir'] for r in rows)
    print(f'核验通过：{len(plan)} 组，撤回 {len(rows)} 张（A {by_kind["A"]} / D {by_kind["D"]}）')
    print('按目录：', dict(by_dir))
    print('新增 provenance 条目合计：', sum(m["prov_added"] for m in merges))
    conflict = [m for m in merges if len(m['alt_after']) > len(m['alt_before'])]
    print('label_alt 有增益的卡：', len(conflict))
    for m in conflict:
        print('   ', m['keep'], m['alt_before'], '->', m['alt_after'])

    PLAN.write_text(json.dumps({'rows': rows,
                                'merges': [{k: v for k, v in m.items() if k != 'new_text'} for m in merges]},
                               ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    # 清单
    L = ['# A/D 类重复卡合并清单（2026-12-07）', '',
         f'共 **{len(plan)} 组**，撤回 **{len(rows)}** 张卡（A 类 {by_kind["A"]}、D 类 {by_kind["D"]}），'
         f'原卡 {len(rows)+len(plan)} 张 → 合并后 {len(plan)} 张，净减 {len(rows)}。', '',
         '撤回卡的 `provenance` 全部并入保留卡（去重后新增 '
         f'{sum(m["prov_added"] for m in merges)} 条来源），`label_alt` 一并合并；'
         f'保留卡 `summary` 为空的 {sum(1 for m in merges if any("继承" in n for n in m["notes"]))} 张从撤回卡继承。', '',
         '| # | 类 | 说明 / 外文名 | 目录 | 保留 | 保留 label | 撤回 | 撤回 label | 撤回卡来源 |',
         '|---|---|---|---|---|---|---|---|---|']
    for i, r in enumerate(rows, 1):
        L.append(f"| {i} | {r['kind']} | {r['name']} | {r['dir']} | `{r['keep']}` | {r['keep_label']} "
                 f"| `{r['drop']}` | {r['drop_label']} | {r['drop_src']} |")
    L += ['', '---', '', '## 分组明细', '']
    cur = None
    for r in rows:
        if (r['kind'], r['name']) != cur:
            cur = (r['kind'], r['name'])
            L.append(f"### {r['kind']} · {r['name']}")
        L.append(f"- 保留 `{r['keep']}`（{r['keep_label']}，{r['keep_src']}）：{r['keep_sum'][:150]}")
        L.append(f"  - 并入 `{r['drop']}`（{r['drop_label']}，{r['drop_src']}）")
    REPORT.write_text('\n'.join(L) + '\n', encoding='utf-8')
    print('清单 →', REPORT.relative_to(ROOT))
    print('计划 →', PLAN.relative_to(ROOT))

    if not a.apply:
        print('（dry-run，未写库）')
        return

    BK.mkdir(parents=True, exist_ok=True)
    for m in merges:
        p = idx[m['keep']]
        shutil.copy2(p, BK / f"keep-{p.name}")
        p.write_text(m['new_text'], encoding='utf-8')
    moved = 0
    for d in drops_all:
        src = idx[d]
        shutil.copy2(src, BK / src.name)
        src.unlink()
        moved += 1
    print('合并保留卡:', len(merges), '张；删除撤回卡:', moved, '张')

    pair_by_drop = {r['drop']: r['keep'] for r in rows}

    # 卡片内对撤回 uid 的引用改指保留 uid
    fix_ref = 0
    pat = {d: re.compile(r'\b' + re.escape(d) + r'\b') for d in drops_all}
    for p in KB.rglob('*.yaml'):
        if p.name == 'types.yaml' or p.stem in drops_all:
            continue
        t = p.read_text(encoding='utf-8')
        nt = t
        for d, rx in pat.items():
            nt = rx.sub(pair_by_drop[d], nt)
        if nt != t:
            shutil.copy2(p, BK / f'ref-{p.name}')
            p.write_text(nt, encoding='utf-8')
            fix_ref += 1
    print('改指保留 uid 的引用卡:', fix_ref)

    touched = []
    for lp in sorted((ROOT / '03-processing').glob('*/candidate-ledger.jsonl')):
        rl = [json.loads(l) for l in lp.read_text(encoding='utf-8').splitlines() if l.strip()]
        n = 0
        for x in rl:
            pl = x.get('payload') or {}
            uid = pl.get('unit_id')
            km = pl.get('knowledge_match') or {}
            hit = uid if uid in pair_by_drop else next(
                (rf for rf in (km.get('target_refs') or []) if rf in pair_by_drop), None)
            if not hit:
                continue
            notes = f'全库重复卡合并：{hit} 已撤回（backup-dup-2026-12-07），并入 {pair_by_drop[hit]}'
            if x.get('state') != 'duplicate_skipped':
                x['state'] = 'duplicate_skipped'
                x.setdefault('decision', {})['reason'] = '与库内既有卡为同一实体，合并'
                n += 1
            pl['knowledge_match'] = {'status': 'existing_target',
                                     'target_refs': [pair_by_drop[hit]], 'notes': notes}
        if n:
            c = Counter(t['state'] for t in rl)
            lp.write_text('\n'.join(json.dumps(t, ensure_ascii=False) for t in rl) + '\n', encoding='utf-8')
            man = lp.parent / 'manifest.json'
            mm = json.loads(man.read_text(encoding='utf-8'))
            mm['candidate_counts'] = {'total': len(rl),
                                      **{k: c.get(k, 0) for k in
                                         ['pending', 'applied', 'blocked', 'deferred', 'duplicate_skipped']}}
            sm = lp.parent / 'summary.md'
            if sm.exists():
                sl = sm.read_text(encoding='utf-8').splitlines()
                for i, ln in enumerate(sl):
                    if ln.startswith('累计'):
                        sl[i] = (f"累计{len(rl)}候选：pending {c.get('pending',0)}、"
                                 f"duplicate_skipped {c.get('duplicate_skipped',0)}、"
                                 f"deferred {c.get('deferred',0)}、blocked {c.get('blocked',0)}、"
                                 f"applied {c.get('applied',0)}。")
                sm.write_text('\n'.join(sl) + '\n', encoding='utf-8')
            mm.setdefault('output_hashes', {})
            for fn in ('candidate-ledger.jsonl', 'source-map.jsonl', 'semantic-units.jsonl', 'summary.md'):
                q = lp.parent / fn
                if q.exists():
                    mm['output_hashes'][fn] = 'sha256:' + hashlib.sha256(q.read_bytes()).hexdigest()
            man.write_text(json.dumps(mm, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            touched.append((lp.parent.name, n))
    print('账本同步：')
    for t in touched:
        print('  ', t)


if __name__ == '__main__':
    main()
