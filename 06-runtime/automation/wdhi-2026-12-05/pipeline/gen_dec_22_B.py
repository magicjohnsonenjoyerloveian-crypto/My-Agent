#!/usr/bin/env python3
"""生成 第22章 1-200 行 非人物实体裁决 JSONL。"""
import json, pathlib

OUT = pathlib.Path(__file__).with_name('decisions-22-B.jsonl')
SRC = '02-sources/2026-margolin-world-design-history-ii/第22章法国/full22.md'
rows = []
n = [0]


def D(ut, uid, label, line, text, alt=None, fields=None):
    n[0] += 1
    d = {'candidate_id': f'cand-wdhi2-22-B-{n[0]:03d}', 'unit_type': ut, 'unit_id': uid, 'label': label,
         'label_alt': [{'value': v, 'script': s, 'kind': k} for v, s, k in (alt or [])],
         'source_file': SRC, 'line': line, 'quote': '', 'summary': text, 'card_fields': fields or {},
         'decision': {'status': 'approved', 'reason': '源文述及该实体，语义判为' + ut,
                      'decided_by': 'Agent', 'decided_at': '2026-12-07'},
         'state_target': 'applied'}
    if ut == 'term':
        d['definition'] = d.pop('summary')
    rows.append(d)


# institutions
D('institution', 'ins-0398', '艺术家-装饰家协会', 9, '1901年成立的法国装饰艺术家组织（SAD），自办年度沙龙并筹办1925年装饰艺术博览会。', [('SAD', 'en', '异名')], {'institution_kind': '其他'})
D('institution', 'ins-0399', '慕尼黑工坊', 9, '1910年在秋季沙龙举办家具展的德国工坊，促使法国人筹办国际装饰艺术展。', [], {'institution_kind': '其他'})
D('institution', 'ins-0400', '法国艺术品公司', 13, '苏与米尔成立的公司，其家具由博雷尔与萨瓦里公司批量制造。', [], {'institution_kind': '其他'})
D('institution', 'ins-0401', '博雷尔与萨瓦里', 13, '原为战时物资供应商的航空公司，战后批量制造苏与米尔的家具。', [], {'institution_kind': '其他'})
D('institution', 'ins-0402', '马丁工作室', 13, '保罗·波切利的新艺术运动工作室，法国艺术品公司成员曾在此学习。', [], {'institution_kind': '其他'})
D('institution', 'ins-0403', '现代室内装饰', 15, 'D.I.M. 工作室，总监为朱伯特与佩蒂特；承接家具、灯具、纺织品与地毯设计。', [('D.I.M.', 'en', '异名')], {'institution_kind': '其他'})
D('institution', 'ins-0404', '多米尼克工作室', 15, '1922年多明与桧林创办的工作室（Dominique），承接多种设计业务。', [('Dominique', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0405', '普里马韦拉', 17, '巴黎春天百货的应用艺术工作室（Primavera），由吉列尔建立。', [('Primavera', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0406', '拉·迈特瑞斯', 17, '拉斐德百货商店的设计工作室，由杜弗莱纳领导。', [('La Maîtrise', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0407', '波莫纳', 17, '乐蓬马歇百货公司的工作室，由福洛负责。', [('Pomone', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0408', '拉麦森现代', 17, '迈耶-格雷夫经营的工作室（La Maison Moderne），杜弗莱纳曾管理。', [('La Maison Moderne', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0409', '斯塔迪', 17, '附属于卢浮尔百货商场的工作室（Studium），由科尔曼与玛泰特领导。', [('Studium', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0410', '巴黎春天', 17, '法国百货公司，设普里马韦拉应用艺术工作室。', [], {'institution_kind': '其他'})
D('institution', 'ins-0411', '拉斐德百货商店', 17, '法国百货公司，设拉·迈特瑞斯工作室。', [], {'institution_kind': '其他'})
D('institution', 'ins-0412', '乐蓬马歇百货公司', 17, '法国百货公司，设波莫纳工作室。', [], {'institution_kind': '其他'})
D('institution', 'ins-0413', '卢浮尔大型百货商场', 17, '法国百货商场，设斯塔迪工作室。', [], {'institution_kind': '其他'})
D('institution', 'ins-0414', '现代艺术家联盟', 117, '1929年SAD部分成员退出后组建（UAM），涵盖建筑师、设计师与平面设计师。', [('UAM', 'en', '异名')], {'institution_kind': '其他'})
D('institution', 'ins-0415', '国际现代建筑协会', 117, 'CIAM，在年会上讨论大众住宅与大批量生产议题。', [('CIAM', 'en', '异名')], {'institution_kind': '其他'})
D('institution', 'ins-0416', '家居艺术沙龙', 123, '1923年成立，独立于SAD，展示大批量制造的家居用品。', [], {'institution_kind': '其他'})
D('institution', 'ins-0417', '家庭组织协会', 123, '博尼格1926年创办，旨在提高家务劳动效率。', [], {'institution_kind': '其他'})
D('institution', 'ins-0418', '法国国家铁路', 138, '多特里与帕孔在1920年代后期为其设计机车、车厢与车站。', [], {'institution_kind': '其他'})
D('institution', 'ins-0419', '标致公司', 142, '法国汽车制造商；1889年展出蒸汽三轮车，1900年成为法国领先汽车商。', [('Peugeot', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0420', '雷诺', 155, '法国汽车公司，1899年推出新车；以耐久性与经济油耗著称。', [('Renault', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0421', '维尔森', 142, '为特殊客户生产汽车的法国公司。', [], {'institution_kind': '其他'})
D('institution', 'ins-0422', '普尔图公司', 144, '法国定制车身厂；首席设计师普尔图设计标致日食401车身。', [], {'institution_kind': '其他'})
D('institution', 'ins-0423', '米其林公司', 170, '轮胎制造商，收购雪铁龙公司并接管经营。', [('Michelin', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0424', '法国航空', 172, '1933年五家法国航空公司合并组成，后成为法国国家乘用飞机公司。', [], {'institution_kind': '其他'})
D('institution', 'ins-0425', '法国建筑公司', 191, '布兰奇兄弟的公司，建造国际殖民地展的吴哥窑复制品。', [], {'institution_kind': '其他'})
D('institution', 'ins-0426', '跨大西洋总公司', 197, '运营法国客轮船队的公司，建造「法兰西」号与「诺曼底」号。', [], {'institution_kind': '其他'})

# works
D('work', 'wrk-1160', '《凡尔赛条约》', 5, '一战后法国强行提出的条约，沉重打击德国并规定赔款。', [], {'work_kind': '其他'})
D('work', 'wrk-1161', '《鹦鹉》', 37, '让·迪帕所作巨幅异国情调绘画，悬于收藏家之家大沙龙壁炉上方。', [], {'work_kind': '图'})
D('work', 'wrk-1162', '《亚维农少女》', 44, '毕加索画作，杜塞曾收藏后售出。', [], {'work_kind': '图'})
D('work', 'wrk-1163', '《曲折》', 57, '荷兰表现主义建筑师与设计师围绕的杂志（Wendingen）。', [('Wendingen', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1164', '《新精神》', 67, '勒·柯布西耶、奥泽方与德尔梅1919年创办的杂志（L\'Esprit Nouveau）。', [("L'Esprit Nouveau", 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1165', '《纯粹主义》', 67, '刊于《新精神》第四期的文章，勒·柯布西耶与奥泽方宣传纯粹主义艺术。', [], {'work_kind': '其他'})
D('work', 'wrk-1166', '《走向新建筑》', 69, '勒·柯布西耶1923年出版的著作（Vers une architecture），倡机器美学。', [('Vers une architecture', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1167', '当代城市', 67, '勒·柯布西耶1922年展出的城市规划方案，以绿地和高速公路分隔成排住宅，可容300万居民。', [], {'work_kind': '其他'})
D('work', 'wrk-1168', '《391》', 82, '毕卡比亚在巴黎继续出版的先锋派报纸。', [], {'work_kind': '其他'})
D('work', 'wrk-1169', '《达达公报》', 82, '查拉指导下出版的两本达达杂志之一。', [], {'work_kind': '其他'})
D('work', 'wrk-1170', '《达达电话》', 82, '查拉指导下出版的两本达达杂志之一。', [], {'work_kind': '其他'})
D('work', 'wrk-1171', '《文学》', 82, '阿拉贡、布莱顿与苏波特编辑的杂志（Littérature），毕卡比亚为其设计封面。', [('Littérature', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1172', '《带刺的心灵》', 90, '查拉创办的新期刊（Le Coeur à Barbe），仅出一期，1922年4月出版（图22.06）。', [('Le Coeur à Barbe', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1173', '《气心》', 90, '查拉的戏剧，在「带刺的心灵之夜」上演。', [], {'work_kind': '其他'})
D('work', 'wrk-1174', '《无情的女人》', 96, '马切尔·赫比尔的电影，马莱特-史提文斯与雷格尔为其设计现代主义道具。', [], {'work_kind': '其他'})
D('work', 'wrk-1175', '《今日装饰艺术》', 106, '勒·柯布西耶1925年出版的文集（L\'Art décoratif d\'aujourd\'hui），收录《新精神》论文。', [("L'Art décoratif d'aujourd'hui", 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1176', '《利润与损失》', 195, '艾里布1931年发表的文章，主张机器摧毁了法国装饰艺术，呼吁回归手工艺。', [], {'work_kind': '其他'})
D('work', 'wrk-1177', '《北线快车》', 138, '卡桑德拉为法国铁路设计的海报，以斜角表现运动中的火车。', [], {'work_kind': '图'})
D('work', 'wrk-1178', '《北部之星》', 138, '卡桑德拉为法国铁路设计的海报，以收束到消失点的线条象征速度（图22.17）。', [], {'work_kind': '图'})
D('work', 'wrk-1179', '《蓝鸟》', 138, '卡桑德拉为火车与铁路设计的经典海报之一。', [], {'work_kind': '图'})
D('work', 'wrk-1180', '《地平线》', 138, '诺曼·贝尔·盖迪斯的著作，提出流线型火车设计。', [('Horizons', 'en', '外文')], {'work_kind': '其他'})

# terms
D('term', 'trm-0620', '装饰艺术', 19, '1920年代广泛应用的风格（Art Deco），融合历史主义与风格派、构成主义的几何化倾向。', [('Art Deco', 'en', '外文')], {'term_kind': '概念'})
D('term', 'trm-0621', '回归秩序', 11, '一战后法国反对新艺术运动繁复装饰、提倡古典主义与理性主义节制品格的运动。', [], {'term_kind': '概念'})
D('term', 'trm-0622', '机器美学', 69, '勒·柯布西耶所倡，以机器为设计理想模板、住宅为居住的机器。', [], {'term_kind': '概念'})
D('term', 'trm-0623', '新精神', 65, '阿波利奈尔1917年讲座提出的概念，将之等同于古典主义的秩序与责任。', [], {'term_kind': '概念'})
D('term', 'trm-0624', '纯粹主义', 67, '勒·柯布西耶与奥泽方倡导的艺术主张，赞颂立方体、圆锥体、球体等纯粹形式。', [], {'term_kind': '概念'})
D('term', 'trm-0625', '奥弗斯主义', 96, '德劳内夫妇以几何形式创作彩色抽象画的风格，亦称同存主义。', [], {'term_kind': '概念'})

# places
D('place', 'plc-0128', '巴黎', 9, '法国首都，国际装饰艺术展、各设计工作室与百货公司的中心。', [('Paris', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0129', '斯特拉斯堡', 59, '法国城市，黎明宫咖啡舞蹈厅所在。', [('Strasbourg', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0130', '波尔多', 78, '法国城市，其附近有佩萨克工人住宅。', [('Bordeaux', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0131', '马赛', 182, '法国城市，1906至1922年间举办过殖民地展览。', [('Marseille', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0132', '荷兰', 57, '风格派运动发源地；1925年博览会荷兰展厅由表现主义建筑师主导。', [('Netherlands', 'en', '外文')], {'place_kind': '区域'})
D('place', 'plc-0133', '索肖', 153, '标致公司组装生产线所在，其空气动力学车系因之得名「索肖火箭」。', [('Sochaux', 'en', '外文')], {'place_kind': '城'})

# events
D('event', 'evt-0076', '1925年装饰艺术博览会', 106, '1925年巴黎国际装饰艺术与现代工业博览会，法国馆只展奢侈品，苏联展厅由梅尔尼科夫设计。', [], {'event_kind': '其他', 'occurred_at': {'from': 1925, 'to': 1925}})
D('event', 'evt-0077', '国际殖民地展', 182, '1931年巴黎举办的殖民地展览，展出土著建筑与工艺品，宣扬法国教化使命。', [], {'event_kind': '其他', 'occurred_at': {'from': 1931, 'to': 1931}})

# architectures
D('architecture', 'ach-0078', '收藏家之家', 37, '1925年博览会最受好评的展区，帕图设计建筑，鲁尔曼设计大沙龙，主题为音乐。', [], {'site_ref': 'plc-0128', 'footprint_area': None, 'storey_count': None, 'function_primary': '展示', 'condition': '毁',
   'construction_phases': [{'period': {'from': 1925, 'to': 1925}, 'change_kind': '始建', 'sponsor_ref': 'unresolved: 源文未载营建主体', 'evidence_ref': 'unresolved: 源文未载'}]})
D('architecture', 'ach-0079', '新精神馆', 71, '勒·柯布西耶为1925年博览会设计的「每个人的住宅」，以标准元素制造，由伏瓦辛资助。', [], {'site_ref': 'plc-0128', 'footprint_area': None, 'storey_count': None, 'function_primary': '居住', 'condition': '毁',
   'construction_phases': [{'period': {'from': 1925, 'to': 1925}, 'change_kind': '始建', 'sponsor_ref': 'per-1380', 'evidence_ref': 'unresolved: 源文未载'}]})
D('architecture', 'ach-0080', '黎明宫', 59, '斯特拉斯堡的咖啡舞蹈厅，凡·杜斯伯格主持室内设计，阿尔普夫妇分担酒吧与茶室。', [], {'site_ref': 'plc-0129', 'footprint_area': None, 'storey_count': None, 'function_primary': '商业', 'condition': '已改建',
   'construction_phases': [{'period': {'from': None, 'to': None}, 'change_kind': '未载', 'sponsor_ref': 'unresolved: 源文未载营建主体', 'evidence_ref': 'unresolved: 源文未载具体年份'}]})
D('architecture', 'ach-0081', '萨伏耶别墅', 78, '勒·柯布西耶在巴黎外设计的别墅，为其新精神馆之后的重要委托。', [], {'site_ref': 'unresolved: 源文载「巴黎外」，库内无具体 plc 卡', 'footprint_area': None, 'storey_count': None, 'function_primary': '居住', 'condition': '存',
   'construction_phases': [{'period': {'from': None, 'to': None}, 'change_kind': '始建', 'sponsor_ref': 'unresolved: 源文未载营建主体', 'evidence_ref': 'unresolved: 源文未载具体年份'}]})
D('architecture', 'ach-0082', '塔尔博特公寓', 49, '格雷为塔尔博特夫人设计的整套公寓室内，耗时约四年，门厅覆漆艺面板。', [], {'site_ref': 'plc-0128', 'footprint_area': None, 'storey_count': None, 'function_primary': '居住', 'condition': '未载',
   'construction_phases': [{'period': {'from': None, 'to': None}, 'change_kind': '未载', 'sponsor_ref': 'per-1369', 'evidence_ref': 'unresolved: 源文未载具体年份'}]})

with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('wrote', len(rows), '->', OUT)
