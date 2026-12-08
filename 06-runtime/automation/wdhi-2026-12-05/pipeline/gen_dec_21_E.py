#!/usr/bin/env python3
"""生成 第21章 301-450 行 作品/术语/地点/事件/建筑 裁决 JSONL。"""
import json, pathlib

OUT = pathlib.Path(__file__).with_name('decisions-21-E.jsonl')
SRC = '02-sources/2026-margolin-world-design-history-ii/第21章魏玛德国/full21.md'
rows = []
seq = [0]


def D(utype, uid, label, line, text, alt=None, fields=None, state='applied', km=None):
    seq[0] += 1
    d = {
        'candidate_id': f'cand-wdhi2-21-E-{seq[0]:03d}',
        'unit_type': utype, 'unit_id': uid, 'label': label,
        'label_alt': [{'value': v, 'script': s, 'kind': k} for v, s, k in (alt or [])],
        'source_file': SRC, 'line': line, 'quote': '', 'summary': text,
        'card_fields': fields or {},
        'decision': {'status': 'approved', 'reason': '源文述及该实体，语义判为' + utype,
                     'decided_by': 'Agent', 'decided_at': '2026-12-07'},
        'state_target': state,
    }
    if utype == 'term':
        d['definition'] = d.pop('summary')
    if km:
        d['knowledge_match'] = km
    rows.append(d)


def DUP(utype, label, line, target):
    D(utype, target, label, line, f'库内已有同实体卡 {target}，本处为再次提及，不重复建卡。',
      state='duplicate_skipped', km={'status': 'existing_target', 'target_refs': [target], 'notes': '本包前批已建卡'})


# ---- work ----
D('work', 'wrk-1093', '《法兰克福记录者》', 302, '法兰克福市政府定期出版的家具目录（Frankfurt Register），载录电灯、灯具配件与桌椅床等产品。', [('Frankfurt Register', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1094', '法兰克福厨房', 306, '许特·利霍茨基设计的整体厨房，以船上厨房形式为基础，含自带垃圾桶的砧板与金属食物抽屉（图21.20）。', [], {'work_kind': '其他'})
D('work', 'wrk-1095', '《新家政：家庭管理中的效率研究》', 306, '弗雷德里克著作（The New Housekeeping: Efficiency Studies in Home Management），1922年译成德语，传播合理化家居观念。', [('The New Housekeeping: Efficiency Studies in Home Management', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1096', 'MR10型悬臂钢管椅', 323, '米斯·凡·德·罗1927年设计的镀铬钢管悬臂椅，椅面与靠背用黑色皮革或柳条（图21.21）。', [('MR10', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1097', '西斯卡椅', 332, '布劳耶1928年设计的悬臂椅（Cesca chair），仅结构用钢管，靠背椅面以黑色木材与藤条制作。', [('Cesca chair', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1098', '布尔诺椅', 334, '米斯为布尔诺图根德哈特住宅设计的悬臂椅（Brno chair），以单根镀铬扁条为框架。', [('Brno chair', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1099', '《德国夏天》', 363, '霍尔韦恩1930年所作海报（图21.22）。', [], {'work_kind': '图'})
D('work', 'wrk-1100', '《死亡记分牌》', 367, '报纸（Die Anzeiger），见于科蒂的海报中，一男子坐着阅读该报。', [('Die Anzeiger', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1101', '《朱克》', 378, '德夫克1925年所作海报（图21.23）。', [], {'work_kind': '图'})
D('work', 'wrk-1102', '《关于两个正方形》', 401, '李西茨基出版于柏林的革新性专著（About Two Squares），影响奇肖尔德的新版式。', [('About Two Squares', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1103', '《为了声音》', 401, '李西茨基出版于柏林的专著（For the Voice），与《关于两个正方形》同影响奇肖尔德。', [('For the Voice', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1104', '《注视》', 418, '新广告设计师环出版的刊物（Gefesselter Blick），为魏玛时代重要的新广告设计研究平台（图21.25）。', [('Gefesselter Blick', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1105', '《无名女人》', 405, '乔格·雅各比的海报（Die Frau ohne Namen），奇肖尔德以折角线与电影截图设计。', [('Die Frau ohne Namen', 'en', '外文')], {'work_kind': '图'})
D('work', 'wrk-1106', '《奥赛罗》', 395, '莎士比亚名剧；英国蒙纳公司以其命名自家黑体字。', [], {'work_kind': '其他'})
D('work', 'wrk-1107', '《科隆画报》', 424, '科隆画报杂志（Die Kölnische Illustrierte），仿《柏林画报》而办。', [('Die Kölnische Illustrierte', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1108', '《汉堡画报》', 424, '汉堡画报杂志（Die Hamburger Illustrierte）。', [('Die Hamburger Illustrierte', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1109', '《斯图加特画报》', 426, '斯图加特画报杂志（Die Stuttgarter Illustrierte）。', [('Die Stuttgarter Illustrierte', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1110', '《布拉特画报》', 426, '法兰克福画报（Illustrierte Blatt）。', [('Illustrierte Blatt', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1111', '《慕尼黑画报》', 432, '慕尼黑画报社所办画报，驻柏林办公室主编为洛伦特。', [], {'work_kind': '其他'})
D('work', 'wrk-1112', '《友好》', 426, '乌尔斯坦因出版公司所出思想先进的文化杂志（Uhu）。', [('Uhu', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1113', '《女士》', 426, '女性时尚月刊（Die Dame），乌尔斯坦因出版公司出版。', [('Die Dame', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1114', '《竞技》', 426, '短命体育杂志（Arena），哈特菲尔德任艺术总监。', [('Arena', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1115', '《图片邮报》', 432, '英国画报（Picture Post），依德国模式创办。', [('Picture Post', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1116', '《生活》', 432, '美国画报（Life），依德国模式创办。', [('Life', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1117', '《失败》', 436, '马利克出版社短暂出版的文化政治期刊（Die Pleite）。', [('Die Pleite', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1118', '《反对者》', 436, '马利克出版社出版的文化政治期刊（Der Gegner）。', [('Der Gegner', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1119', '《油》', 440, '辛克莱小说（Oil），1927年译出，哈特菲尔德以蒙太奇作封面（图21.26）。', [('Oil', 'en', '外文')], {'work_kind': '其他'})

# ---- term（字体等）----
D('term', 'trm-0607', '商业异体', 384, '德国早期无衬线字体样式（Akzidenz Grotesk），19世纪晚期停用，为德国现代无衬线字体先声。', [('Akzidenz Grotesk', 'en', '外文')], {'term_kind': '器物名'})
D('term', 'trm-0608', '几何体', 384, '艾尔巴尔1926年设计的德国最早现代几何形式无衬线字体（Erbar）。', [('Erbar', 'en', '外文')], {'term_kind': '器物名'})
D('term', 'trm-0609', '未来体', 386, '伦纳设计的无衬线字体（Futura），1927年为鲍尔铸字厂采用，成为广告与现代文学常用字体。', [('Futura', 'en', '外文')], {'term_kind': '器物名'})
D('term', 'trm-0610', '卡贝尔', 390, '柯赫为金世博铸字厂设计的字体（Kabel），以书法笔意与加宽字母为特征。', [('Kabel', 'en', '外文')], {'term_kind': '器物名'})
D('term', 'trm-0611', '齐柏林', 390, '柯赫设计、金世博发行的装饰性字体（Zeppelin），与卡贝尔关系密切。', [('Zeppelin', 'en', '外文')], {'term_kind': '器物名'})
D('term', 'trm-0612', '普利斯玛', 390, '1931年斜纹版本的字体（Prisma），与卡贝尔、齐柏林同系。', [('Prisma', 'en', '外文')], {'term_kind': '器物名'})
D('term', 'trm-0613', '诺伊兰', 395, '柯赫1923年亲刻冲压机所作薄型无衬线黑体字母表（Neuland），外形粗糙如中世纪版画。', [('Neuland', 'en', '外文')], {'term_kind': '器物名'})
D('term', 'trm-0614', '黑人', 395, '鲍尔铸字厂给伯恩哈特所设计字体所取之名（Negro），源文指为蓄意的种族歧视事件。', [('Negro', 'en', '外文')], {'term_kind': '器物名'})
D('term', 'trm-0615', '德国人', 397, '特朗普1935年由「城市」字体组合而成的黑体字（Deutsch）。', [('Deutsch', 'en', '外文')], {'term_kind': '器物名'})
D('term', 'trm-0616', '阴影', 397, '特朗普1937至1945年间所作立体埃及字体（Shadow）。', [('Shadow', 'en', '外文')], {'term_kind': '器物名'})
D('term', 'trm-0617', '符号', 397, '特朗普1955年所作紧缩衬线字体（Signum），具超高X坐标。', [('Signum', 'en', '外文')], {'term_kind': '器物名'})
D('term', 'trm-0618', '柯文纳斯', 397, '赖纳1929至1934年设计的字体（Corvinus），源自19世纪现代风，以手写文字为基础。', [('Corvinus', 'en', '外文')], {'term_kind': '器物名'})
D('term', 'trm-0619', '普朗恩', 401, '李西茨基的多元素绘画作品（Proun），其版式革新与此相关。', [('Proun', 'en', '外文')], {'term_kind': '概念'})

# ---- place ----
D('place', 'plc-0117', '巴塞罗那', 334, '西班牙城市，1929年国际博览会所在，米斯设计德国馆。', [('Barcelona', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0118', '布尔诺', 334, '捷克斯洛伐克城市，图根德哈特住宅所在。', [('Brno', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0119', '乌拉尔山脉', 310, '苏联山脉，马格尼托格尔斯克新工业城市规划所在地。', [('Ural Mountains', 'en', '外文')], {'place_kind': '山川'})
D('place', 'plc-0120', '马格尼托格尔斯克', 310, '苏联乌拉尔山区工业城市，梅率队参与其建筑项目。', [('Magnitogorsk', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0121', '艾森', 413, '德国城市，福克旺工艺美术学校所在。', [('Essen', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0122', '波鸿', 413, '德国鲁尔区工业小镇，广告构造工作室所在。', [('Bochum', 'en', '外文')], {'place_kind': '镇'})
D('place', 'plc-0123', '杜塞多夫', 397, '德国城市，施耐德勒曾在此随贝伦斯与艾姆克学习。', [('Dusseldorf', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0124', '德累斯顿', 367, '德国城市，海报艺术家科蒂居于此。', [('Dresden', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0125', '鲁尔', 413, '德国重工业区域，广告构造服务对象集中于此。', [('Ruhr', 'en', '外文')], {'place_kind': '区域'})

# ---- event ----
D('event', 'evt-0073', '魏森霍夫国际建筑展', 315, '1927年斯图加特举办的住宅设计展，米斯主持，为现代建筑最先进思想的展示平台。', [], {'event_kind': '其他', 'occurred_at': {'from': 1927, 'to': 1927}})
D('event', 'evt-0074', '巴塞罗那国际博览会', 334, '1929年举办，米斯为其设计德国馆并配巴塞罗那椅。', [], {'event_kind': '其他', 'occurred_at': {'from': 1929, 'to': 1929}})

# ---- architecture ----
D('architecture', 'ach-0077', '图根德哈特住宅', 334, '米斯为捷克斯洛伐克布尔诺设计的住宅（Tugendhat house），其间使用布尔诺椅。',
  [('Tugendhat house', 'en', '外文')], {'site_ref': 'plc-0118', 'footprint_area': None, 'storey_count': None, 'function_primary': '居住', 'condition': '存',
       'construction_phases': [{'period': {'from': None, 'to': None}, 'change_kind': '始建',
                                'sponsor_ref': 'unresolved: 源文未载营建主体', 'evidence_ref': 'unresolved: 源文未载具体年份'}]})

# ---- duplicates ----
DUP('work', '《柏林画报》', 424, 'wrk-1059')
DUP('work', '《新青年》', 436, 'wrk-1054')
DUP('work', '《人人足球》', 436, 'wrk-1060')

with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('wrote', len(rows), '->', OUT)
