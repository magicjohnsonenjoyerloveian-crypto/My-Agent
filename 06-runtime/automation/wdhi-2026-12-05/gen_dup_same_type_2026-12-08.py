# -*- coding: utf-8 -*-
"""同类型同名清单（只列同类型；跨类型按用户口径排除）
输出：dup-same-type-2026-12-08.md
"""
import json, glob, os, yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OUT = os.path.dirname(os.path.abspath(__file__))
TYPECN = {'persons': '人', 'works': '著作', 'institutions': '机构', 'architectures': '建筑',
          'terms': '术语', 'events': '事件', 'places': '地点', 'families': '家族', 'procedures': '工艺', 'polities': '政体'}

cards = {}
for p in glob.glob(os.path.join(ROOT, '04-knowledge/*/*.yaml')):
    p2 = p.replace('\\', '/')
    if p2.endswith('types.yaml') or '/quality/' in p2:
        continue
    c = yaml.safe_load(open(p, encoding='utf-8'))
    if isinstance(c, dict) and c.get('unit_id'):
        pr = (c.get('provenance') or [{}])[0]
        cards[c['unit_id']] = {
            'label': c.get('label') or '', 'type': p2.split('/')[-2],
            'alt': [a.get('value') for a in (c.get('label_alt') or [])],
            'cite': os.path.basename(str(pr.get('citation') or '')),
            'loc': pr.get('locator') or '',
        }

plan = [json.loads(l) for l in open(os.path.join(OUT, 'dup-merge-plan-2026-12-08.jsonl'), encoding='utf-8')]


def s(uid):
    c = cards[uid]
    return f"`{uid}` {c['label']}（{c['cite']} {c['loc']}）"


# 本轮补漏：同类型、同一实体，上轮计划未纳入
PATCH = [
    ("per-0396", ["per-1056"], "Thomas Bewick，木口木刻；「比威克」/「比维克」两种译写"),
    ("per-1498", ["per-0501"], "William Nicholson，「尼古尔森」/「尼科尔森」"),
    ("per-1499", ["per-0502"], "James Pryde，「普莱德」/「普瑞德」，与尼科尔森为 Beggarstaffs 搭档"),
    ("per-1511", ["per-0548"], "Bruce Talbert，「塔伯特」/「塔尔伯特」"),
    ("per-1390", ["per-0563"], "Charles Rennie Mackintosh，「雷尼」/「伦尼」"),
    ("per-1199", ["per-0607"], "Hermann Muthesius，「穆特修斯」/「穆特休斯」"),
    ("per-1493", ["per-1068"], "Georges Braque，全名/短名"),
    ("per-1185", ["per-1113"], "Vladimir Mayakovsky，「马雅可夫斯基」/「马雅科夫斯基」"),
    ("per-1618", ["per-1120"], "Wyndham Lewis，全名/短名"),
    ("per-1208", ["per-1126"], "Richard Huelsenbeck，「胡森贝克」/「胡尔森贝克」"),
    ("per-1931", ["per-1165"], "James Montgomery Flagg，「弗拉格」/「弗莱格」"),
    ("per-1188", ["per-1217"], "Vladimir Tatlin，全名/短名"),
    ("per-1210", ["per-2075"], "John Heartfield，「哈特菲尔德」/「赫特菲尔德」"),
    ("per-1221", ["per-2230"], "Ilya Ehrenburg，「爱伦堡」/「埃伦堡」"),
    ("per-1235", ["per-2042"], "Joost Schmidt，「约斯特」/「乔斯特」"),
    ("ach-0041", ["ach-0108"], "Bloemenwerf（凡·德·维尔德自宅），「居住的房子」/「花场」"),
    ("per-1465", ["per-2078"], "Albert Renger-Patzsch，「伦格-帕契」/「伦杰·帕茨西」"),
    ("per-1471", ["per-2115"], "Leonetto Cappiello，「卡皮耶罗」/「卡皮罗」"),
    ("wrk-0158", ["wrk-0159"], "两本同名《排版指南》——**待核，非同一书**：1764 富尼尔·勒·热纳 vs 1818 博多尼遗作；列此处仅为提示，不得合并"),
]
PATCH = [p for p in PATCH if p[0] != 'wrk-0158']

# 同名不同人 / 不同物（不并）
NOT = [
    ("米兰三年展", ["evt-0099", "evt-0109"], "1933 届 / 1936 届两届不同"),
    ("大西部铁路公司", ["ins-0233", "ins-0494"], "加拿大安大略 GWR / 英国 GWR（1921 铁路法四公司之一）"),
    ("工业艺术协会", ["ins-0442", "ins-0544"], "英国 Society of Industrial Artists / 荷兰 Bond voor Kunst in Industrie，外文名不同"),
    ("威廉·莫里斯", ["per-0052", "per-1581"], "工艺美术运动设计师 / 汽车企业家 Lord Nuffield（1877—1963）"),
    ("弗朗西斯·培根", ["per-0179", "per-1560"], "哲学家 1561—1626 / 画家 1909—1992"),
    ("约翰·贝尔", ["per-0395", "per-0484"], "出版商印刷商 1745—1831 / 科尔联络的雕塑家"),
    ("《工业设计史》", ["wrk-0013", "wrk-1275"], "何人可中文教材 / 《1919—1990：设计领地》英文文集"),
    ("《排版指南》", ["wrk-0158", "wrk-0159"], "富尼尔·勒·热纳 1764 / 博多尼遗作 1818，源文明言「同名出版物」"),
    ("《堂·吉诃德》", ["wrk-0319", "wrk-0895"], "1836 插图版书 / 1836 石版海报"),
    ("《生活》", ["wrk-1116", "wrk-1465"], "美国 Life / 捷克 Život"),
    ("《工作》", ["wrk-1386", "wrk-1412", "wrk-1559"], "Das Werk（瑞士）/ Erga（希腊）/ Munka（匈牙利）三刊"),
    ("《广告》", ["wrk-1520", "wrk-1566"], "捷克 Reklama / 克罗地亚 Reklama"),
    ("亨利·科尔 / 亨利·摩尔", ["per-0049", "per-1545"], "不同人"),
    ("特西比乌斯 / 尤西比乌斯", ["per-0105", "per-0244"], "亚历山大里亚发明家 / 教会史家"),
    ("康斯坦丁 / 斯蒂芬·康斯坦丁", ["per-0110", "per-1641"], "罗马皇帝 / 现代学者"),
    ("威廉·佩蒂 / 威廉·佩吉", ["per-0183", "per-0460"], "不同人"),
    ("路易十三 / 十四 / 十五 / 十六", ["per-0255", "per-0205", "per-0415", "per-0416"], "四位法王"),
    ("威廉一世 / 二世 / 三世", ["per-0683", "per-0684", "per-0214"], "三位君主"),
    ("巴耶济德一世 / 二世", ["per-0291", "per-0284"], "两代苏丹"),
    ("塞利姆一世 / 二世", ["per-0285", "per-0292"], "两代苏丹"),
    ("乔治二世 / 三世", ["per-1939", "per-0390"], "两位英王"),
    ("约翰·菲尔 / 约翰·贝尔 / 约翰·菲奇", ["per-0280", "per-0395", "per-0484", "per-0453"], "四人同名不同姓，编辑距离误配"),
    ("约翰·坎贝尔 / 约翰·贝尔", ["per-0333", "per-0395", "per-0484"], "不同人"),
    ("那卡斯·奥斯曼 / 奥斯曼", ["per-0295", "per-0633"], "16 世纪奥斯曼宫廷细密画家 / 豪斯曼男爵（巴黎改造，1809—1891）"),
    ("詹姆斯·波特 / 瓦特 / 赖特", ["per-0330", "per-0368", "per-0934"], "三人"),
    ("乔治·杰克 / 乔治·杰森", ["per-0539", "per-0762"], "George Jack（莫里斯商行家具）/ Georg Jensen（丹麦银匠）"),
    ("安娜·西蒙斯 / 安娜·西格斯", ["per-0604", "per-2238"], "不同人（后者为作家 Anna Seghers）"),
    ("乔治·瓦利斯 / 乔治·科利斯", ["per-0848", "per-0850"], "伯明翰设计学校校长 / 科利斯蒸汽机设计者"),
    ("埃尔特 / 埃尔特", ["per-1249", "per-1459"], "Hans Rudi Erdt（1881—1918，德国海报）/ Erté（Romain de Tirtoff，时装插画）。注：per-1459 自己与 per-1902「厄特」同人、已在第一表合并，但不可与 Erdt 并"),
    ("雷内·朱伯特 / 雷内·朱伯", ["per-1344", "per-1464"], "D.I.M. 工作室总监 / 摄影家 René Zuber"),
    ("保罗·德尔梅 / 保罗·德尔沃", ["per-1379", "per-1800"], "Dermée（诗人）/ Delvaux（画家）"),
    ("安德烈·布莱顿 / 布莱顿", ["per-1382", "per-1407"], "André Breton / Jules-Louis Breton"),
    ("尼古拉斯 / 玛丽亚·尼古拉斯", ["per-1819", "per-1944"], "Nicolas Vadasz / Maria Nicholas"),
    ("机器画廊 / 机械馆", ["ach-0033", "ach-0035"], "1878 与 1889 两届巴黎博览会"),
]
# 已有计划组需扩一张（不是新组）
EXTEND = [("per-1963", "per-0723", "Kenneth Day 四张写法：计划已并 1671「肯尼思·德」，另漏 0723「肯尼恩·戴」（full17 行596）")]

PEND = [("安布罗斯·希尔", ["per-0571", "per-1530"], "per-1530 明写 Ambrose Heal；per-0571 源行被版面截断、无外文名，不能断言同人")]

gs = [json.loads(l) for l in open(os.path.join(OUT, 'dup-scan-groups.jsonl'), encoding='utf-8')]
cross = [g for g in gs if len({c['type'] for c in g['cards']}) > 1]
seen = {}
for g in cross:
    k = frozenset(c['uid'] for c in g['cards'])
    seen.setdefault(k, g)
cross = list(seen.values())

n_patch_drop = sum(len(p[1]) for p in PATCH)
n_old_drop = sum(len(g['drops']) for g in plan)
L = []
A = L.append
A("# 同类型同名清单（跨类型已排除）")
A("")
A("**口径**：只列同一 `unit_type` 内 label 相同或近同（异写 / 外文名同值）的卡组；跨类型的同名（如 person 与 work 同名）按你的要求不列，仅在最末附组数。")
A("")
A(f"- 同类型可并 **{len(plan) + len(PATCH)}** 组，撤回卡 **{n_old_drop + n_patch_drop + len(EXTEND)}** 张")
A(f"  - 上轮计划（旧清单 78 + 新增 24 + 补漏 3）{len(plan)} 组 / {n_old_drop} 张")
A(f"  - 本轮新查出（上轮漏的异写）{len(PATCH)} 组 / {n_patch_drop} 张")
A(f"- 已有计划组需追加卡 **{len(EXTEND)}** 张")
A(f"- 同名不同人/物 **{len(NOT)}** 组：不并，只建议改 label 消歧")
A(f"- 待核 **{len(PEND)}** 组")
A(f"- 跨类型同名 {len(cross)} 组：已排除")
A("")
A("## 一、可并·上轮计划 101 组")
A("")
A("| # | 类型 | 保留 | 撤回 | 理由 |")
A("|---|---|---|---|---|")
for i, g in enumerate(plan, 1):
    t = TYPECN.get(cards[g['keep']]['type'], cards[g['keep']]['type'])
    dd = '、'.join(f"`{d}` {cards[d]['label']}" for d in g['drops'])
    A(f"| {i} | {t} | `{g['keep']}` {g['keep_label']} | {dd} | {g['why']} |")
A("")
A(f"## 二、可并·本轮补漏 {len(PATCH)} 组（上轮漏查的异写，共 {n_patch_drop} 张）")
A("")
A("| # | 类型 | 保留 | 撤回 | 理由 |")
A("|---|---|---|---|---|")
for i, (k, ds, why) in enumerate(PATCH, 1):
    t = TYPECN.get(cards[k]['type'], '')
    dd = '、'.join(f"`{d}` {cards[d]['label']}" for d in ds)
    A(f"| {i} | {t} | `{k}` {cards[k]['label']} | {dd} | {why} |")
A("")
A(f"## 三、同名不同人 / 不同物 {len(NOT)} 组（**不合并**）")
A("")
A("| # | 类型 | 卡 | 为何不是同一实体 |")
A("|---|---|---|---|")
for i, (name, uids, why) in enumerate(NOT, 1):
    t = TYPECN.get(cards[uids[0]]['type'], '') if uids[0] in cards else ''
    us = '、'.join(f"`{u}` {cards[u]['label']}" if u in cards else f"`{u}` ?" for u in uids)
    A(f"| {i} | {t} | {us} | {why} |")
A("")
A(f"## 五、待核 {len(PEND)} 组")
A("")
for name, uids, why in PEND:
    A(f"- **{name}**：{'、'.join('`%s` %s' % (u, cards[u]['label']) for u in uids)} —— {why}")
A("")
A(f"## 六、跨类型同名 {len(cross)} 组（按你的口径不列细节）")
A("")
for g in cross:
    A(f"- {g['key']}：{' / '.join(c['uid'] + ' ' + c['type'] for c in g['cards'])}")
A("")
A("---")
A("")
A(f"**注**：清单只做定性，未改任何卡。合并执行按「先补漏 {len(PATCH)} 组 + 扩 1 张、后旧清单 {len(plan)} 组」两步走，每步单独备份与验收。")
A(f"库内现 {len(cards)} 卡；两步全并后 {len(cards) - n_old_drop - n_patch_drop - len(EXTEND)} 卡。")

p = os.path.join(OUT, 'dup-same-type-2026-12-08.md')
open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
print('written', p)
print('plan', len(plan), n_old_drop, '| patch', len(PATCH), n_patch_drop, '| not', len(NOT), '| cross', len(cross), '| cards', len(cards))
