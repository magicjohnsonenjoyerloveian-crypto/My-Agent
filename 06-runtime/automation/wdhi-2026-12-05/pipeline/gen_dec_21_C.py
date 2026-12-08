#!/usr/bin/env python3
"""生成 第21章 151-300 行裁决 JSONL。"""
import json, pathlib

OUT = pathlib.Path(__file__).with_name('decisions-21-C.jsonl')
SRC = '02-sources/2026-margolin-world-design-history-ii/第21章魏玛德国/full21.md'
rows = []
seq = [0]


def D(utype, uid, label, line, text, alt=None, fields=None, state='applied', km=None):
    seq[0] += 1
    d = {
        'candidate_id': f'cand-wdhi2-21-C-{seq[0]:03d}',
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


def DUP(utype, uid, label, line, target):
    D(utype, target, label, line, f'库内已有同实体卡 {target}，本处为再次提及，不重复建卡。',
      state='duplicate_skipped', km={'status': 'existing_target', 'target_refs': [target], 'notes': '《世界设计史 I》已建卡'})


# person
D('person', 'per-1240', '埃里希·迪克曼', 152, '包豪斯家具工作室设计师；为霍恩街住宅设计现代风格家具，后主掌哈雷艺校家具工作室。', [('Erich Dieckmann', 'en', '外文')])
D('person', 'per-1241', '阿尔玛·布赫', 154, '包豪斯家具工作室唯一女学生；以模块化系统设计儿童实木家具与玩具。', [('Alma Buscher', 'en', '外文')])
D('person', 'per-1242', '赫伯特·拜耳', 156, '包豪斯学生、后为教员；主持广告与印刷工作室，设计通用字母表。', [('Herbert Bayer', 'en', '外文')])
D('person', 'per-1243', '扬·奇肖尔德', 158, '德国版式设计师；受包豪斯展览启发，倡导新版式。', [('Jan Tschichold', 'en', '外文')])
D('person', 'per-1244', '弗里茨·赫西', 160, '德绍市长；推动包豪斯迁至德绍以建设现代工业城市。', [('Fritz Hesse', 'en', '外文')])
D('person', 'per-1245', '玛格丽特·弗里德兰德·维尔登海恩', 179, '陶艺设计师，包豪斯出身；为柏林皇家瓷厂设计哈雷系列茶具。', [('Marguerite Friedlander-Wildenhain', 'en', '外文')])
D('person', 'per-1246', '特鲁多·佩特里', 179, '陶艺设计师；为柏林皇家瓷厂设计乌尔比诺釉瓷餐具，并为哈雷茶具作金色弦纹。', [('Trude Petri', 'en', '外文')])
D('person', 'per-1247', '巩特尔·旺·佩奇曼', 179, '1929年起任柏林皇家瓷厂设计指导，战前制造联盟领军人物。', [('Günther von Pechmann', 'en', '外文')])
D('person', 'per-1248', '赫尔曼·格雷奇', 184, '陶瓷设计师；1931年为阿茨贝格设计1382号功能主义餐具。', [('Herman Gretsch', 'en', '外文')])
D('person', 'per-1249', '汉斯·鲁迪·埃尔特', 186, '柏林海报艺术家；受欧宝委托设计海报。', [('Hans Rudi Erdt', 'en', '外文')])
D('person', 'per-1250', '约瑟夫·奥布里奇', 186, '奥地利分离派建筑师；1907年为欧宝绘制新式车身，未付诸生产。', [('Joseph Olbrich', 'en', '外文')])
D('person', 'per-1251', '爱德蒙·仑普勒', 188, '维也纳航空工程师；提出流线型车身概念，1921年展出泪滴车。', [('Edmund Rumpler', 'en', '外文')])
D('person', 'per-1252', 'O. W. H. 哈丹克', 202, '商业艺术家；1928年受霍希公司委托设计汽车样式。', [('O. W. H. Hadank', 'en', '外文')])
D('person', 'per-1253', '奥古斯特·霍希', 202, '霍希公司创办者，另创奥迪；1932年诸厂合并为奥迪公司。', [('August Horch', 'en', '外文')])
D('person', 'per-1254', '威廉·梅耶胡佛', 204, '宝马首席设计师；30年代后期带领设计部门确立宝马样式。', [('Wilhelm Meyerhuber', 'en', '外文')])
D('person', 'per-1255', '卡西米尔·马列维奇', 254, '苏俄至上主义艺术家；著《抽象世界》，列入包豪斯丛书。', [('Kazimir Malevich', 'en', '外文')])
D('person', 'per-1256', '路西娅', 254, '莫霍利·纳吉第一任妻子；拍摄大量包豪斯照片，为丛书供图。', [('Lucia Moholy', 'en', '外文')])
D('person', 'per-1257', '汉斯·迈耶', 219, '瑞士建筑师；1927年主持包豪斯建筑学院，1928年接任校长。', [('Hannes Meyer', 'en', '外文')])
D('person', 'per-1258', '根塔·斯托尔兹', 219, '包豪斯纺织工作室管理者；引入机械化生产新材料教学。', [('Gunta Stölzl', 'en', '外文')])
D('person', 'per-1259', '汉尼克·舍佩尔', 219, '包豪斯壁画工作室负责人；设计校舍墙面色彩体系与墙纸。', [('Hinnerk Scheper', 'en', '外文')])
D('person', 'per-1260', '古斯塔夫·哈森福鲁格', 262, '包豪斯学生；以亚伯斯模块单元制木制折叠桌椅。', [('Gustav Hassenpflug', 'en', '外文')])
D('person', 'per-1261', '欣·布雷登迪克', 262, '包豪斯学生；以钢管与胶合板设计折叠椅。', [('Hin Bredendieck', 'en', '外文')])
D('person', 'per-1262', '沃尔特·佩德汉斯', 264, '工业与肖像摄影师；掌管包豪斯摄影工作室，擅静物特写。', [('Walter Peterhans', 'en', '外文')])
D('person', 'per-1263', '埃米尔·拉施', 264, '墙纸生产商；委托包豪斯壁画工作室设计墙纸，首年售出450万卷。', [('Emil Rasch', 'en', '外文')])
D('person', 'per-1264', '米斯·凡·德·罗', 270, '建筑师；1930年接任包豪斯校长，将重心转向建筑与室内设计。', [('Mies van der Rohe', 'en', '外文')])
D('person', 'per-1265', '丽丽·莱许', 270, '室内建筑师；1932年起掌管包豪斯室内设计学院兼纺织工作室。', [('Lilly Reich', 'en', '外文')])
D('person', 'per-1266', '阿尔弗雷德·阿恩特', 272, '包豪斯出身建筑师；在室内设计研讨中关注独户住宅问题。', [('Alfred Arndt', 'en', '外文')])
D('person', 'per-1267', '克里斯汀·戴尔', 276, '曾任包豪斯金属工作室技术教员；在法兰克福开展类似项目。', [('Christian Dell', 'en', '外文')])
D('person', 'per-1268', '伯恩哈德·潘科', 276, '斯图加特艺术学院领导者，青年风格设计师；发展家居与版式设计项目。', [('Bernhard Pankok', 'en', '外文')])
D('person', 'per-1269', '保罗·泰尔施', 278, '哈雷艺术和设计学院创办者；以艺术项目与工业原型工作室实践制造联盟理念。', [('Paul Tiersch', 'en', '外文')])
D('person', 'per-1270', '沃尔夫冈·廷佩尔', 282, '包豪斯金属工作室出身的设计师；以灯具、碗、茶壶等金属产品著称。', [('Wolfgang Tümpel', 'en', '外文')])
D('person', 'per-1271', '久洛·帕普', 284, '曾在包豪斯随莫霍利学习金属工艺；后任教于伊顿学校。', [('Gyula Pap', 'en', '外文')])
D('person', 'per-1272', '奥托·恩贝尔', 284, '又名恩波，摄影记者；曾在伊顿学校任教。', [('Otto Umbehr', 'en', '外文'), ('Umbo', 'en', '外文')])
D('person', 'per-1273', '费迪南·克莱默', 300, '建筑师；入法兰克福市政建设部门，设计标准化廉价家具与克莱默加热器。', [('Ferdinand Kramer', 'en', '外文')])
D('person', 'per-1274', '弗兰兹·舒斯特', 300, '奥地利设计师；与克莱默合作设计法兰克福标准化家具。', [('Franz Schuster', 'en', '外文')])

# institution
D('institution', 'ins-0345', '西门子公司', 166, '德国电器公司，以电话商业起家后扩展小家电，为通用电气竞争对手；有普罗多斯流水线。', [('Siemens & Halske', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0346', '德国标准委员会', 168, '1916年成立，推行效率方案与标准化生产，出版德国工业标准（DIN）。', [], {'institution_kind': '官署'})
D('institution', 'ins-0347', '耶钠玻璃厂', 172, '玻璃制造厂；马克斯与华根菲尔德为其设计玻璃咖啡壶。', [], {'institution_kind': '其他'})
D('institution', 'ins-0348', '肖特公司', 177, '玻璃制造商；华根菲尔德为其设计茶具等玻璃器皿。', [('Schott', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0349', '柏林皇家瓷厂', 179, '德国瓷器厂（KPM）；弗里德兰德·维尔登海恩与佩特里的设计使其引领现代陶瓷生产。', [('KPM', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0350', '哈雷工艺美术学校', 184, '马克斯离开包豪斯后前往任教的艺术学校。', [], {'institution_kind': '其他'})
D('institution', 'ins-0351', '阿茨贝格', 184, '陶瓷生产商；格雷奇1931年为其设计1382号功能主义餐具。', [('Arzberg', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0352', '戴姆勒奔驰', 186, '德国汽车生产商，最早研发全冲程引擎；1926年与奔驰合并。', [], {'institution_kind': '其他'})
D('institution', 'ins-0353', '欧宝', 186, '德国汽车公司，最早正式引入设计；1909年设计医生汽车，1924年产树蛙。', [('Opel', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0354', '霍希公司', 202, '1899年创办的豪华汽车厂；1928年委托哈丹克设计汽车样式。', [('Horch', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0355', '奥迪', 202, '奥古斯特·霍希所创汽车公司；1932年与霍希等合并为新的奥迪公司。', [('Audi', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0356', '宝马', 204, '巴伐利亚汽车制造厂简称（BMW），1928年成立，30年代后期形成独特样式。', [('BMW', 'en', '外文'), ('巴伐利亚汽车制造厂', 'zh', '异名')], {'institution_kind': '其他'})
D('institution', 'ins-0357', '阿德勒公司', 209, '德国汽车厂，兼产自行车、打字机与摩托车；30年代委托格罗皮乌斯设计车身。', [('Adler', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0358', '通用汽车公司', 198, '美国汽车公司，1929年收购欧宝；其普利茅斯车型影响欧宝士官型。', [('General Motors', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0359', '雪铁龙公司', 198, '法国汽车公司；以欧宝树蛙为参考模型。', [('Citroen', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0360', '容克斯飞机厂', 264, '德绍飞机厂；施密特的部门为其设计展览。', [('Junkers', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0361', 'I. G. 法尔本', 264, '德国大型化学工厂；委托包豪斯广告印刷工作室承接其报纸广告。', [('I.G. Farben', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0362', '社会主义建筑组织', 294, '投资布里茨住宅的建房组织（GEHAG），旨在为工薪阶层提供廉价都市住宅。', [('GEHAG', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0363', '豪斯特', 300, '法兰克福市政府设立的非营利性家具生产商（Hausrat），批量生产标准化家具。', [('Hausrat', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0364', '哈雷艺术和设计学院', 278, '1915年成立的艺术设计学院（Burg Giebichenstein）；1928年马克斯任校长。', [('Burg Giebichenstein', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0365', '伊顿学校', 284, '伊顿1926年在柏林开办的私立艺术学校，教授基础艺术教育。', [], {'institution_kind': '其他'})
D('institution', 'ins-0366', '黎曼学校', 286, '黎曼夫妇1902年创办于柏林的实用美术学校，以橱窗展示见长。', [('Riemann-Schule', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0367', '德绍市政府', 224, '出资兴建包豪斯校舍的市政当局。', [], {'institution_kind': '官署'})
D('institution', 'ins-0368', '图林根议会', 160, '1924年右翼分子入选后缩减包豪斯经费并关闭学校。', [], {'institution_kind': '官署'})
D('institution', 'ins-0369', '康汀·马修', 232, '莱比锡灯具制造公司（Körting & Matthiesen），生产布兰德设计的康登台灯。', [('Körting & Matthiesen', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0370', '包豪斯旅', 266, '迈耶带往苏联的包豪斯学生团队，参加斯大林第一个五年计划的建筑项目。', [('Bauhaus Brigade', 'en', '外文')], {'institution_kind': '其他'})

# work
D('work', 'wrk-1073', '《新版式》', 158, '莫霍利·纳吉发表于包豪斯图册的随笔（The New Typography），主张版式无碍于交流、摄影是新海报艺术核心。', [('The New Typography', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1074', '《印刷信息》', 244, '德国专业杂志（Typographische Mitteilungen），1925年10月特刊载奇肖尔德调整的新版式。', [('Typographische Mitteilungen', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1075', '《演讲与写作》', 248, '博斯曼1920年专著（Sprach und Schrift），主张大写字母无效率。', [('Sprach und Schrift', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1076', '《写生教学》', 254, '保罗·克利著作（Pedagogical Sketchbook），列入包豪斯丛书。', [('Pedagogical Sketchbook', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1077', '《点线面》', 254, '瓦西里·康定斯基著作（Point and Line to Plane），列入包豪斯丛书。', [('Point and Line to Plane', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1078', '《抽象世界》', 254, '卡西米尔·马列维奇著作（The Non-Objective World），列入包豪斯丛书。', [('The Non-Objective World', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1079', '通用字母表', 244, '拜耳1925年以纯小写字母设计的通用字母表，以圆环与弧线组合（图21.19）。', [], {'work_kind': '其他'})
D('work', 'wrk-1080', '瓦西里椅', 228, '布劳耶1925年设计的钢管椅，原名以康定斯基命名（Wassily），由标准家具公司引入市场。', [('Wassily', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1081', '康登台灯', 242, '布兰德设计的床头灯（Kandem），灯罩与底座间设可旋转支架（图21.18）。', [('Kandem', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1082', '辛特拉咖啡渗滤壶', 278, '马克斯与华根菲尔德1925至1930年为耶钠玻璃制品公司设计的咖啡壶（Sintrax）。', [('Sintrax coffee percolator', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1083', '哈雷茶具', 182, '弗里德兰德·维尔登海恩设计、佩特里作金色弦纹的茶具（图21.13）。', [], {'work_kind': '其他'})
D('work', 'wrk-1084', '乌尔比诺釉瓷餐具', 184, '佩特里1930至1932年为柏林皇家瓷厂设计的釉瓷餐具，为该校最具代表性的新式陶瓷。', [], {'work_kind': '其他'})
D('work', 'wrk-1085', '树蛙', 196, '欧宝1924年投产的绿色双人座汽车（Tree Frog），德国首款流水线生产的大众汽车（图21.14）。', [('Tree Frog', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1086', '泪滴车', 188, '仑普勒1921年柏林汽车展展出的空气动力学汽车（Tropfen Auto）。', [('Tropfen Auto', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1087', '欧宝13/30', 188, '诺伊曼-尼安德1912年设计的流线型汽车，可与欧宝蛋相比肩。', [], {'work_kind': '其他'})
D('work', 'wrk-1088', '医生汽车', 196, '欧宝1909年设计的廉价汽车（Doctor\'s Car），为其大众化探索第一步。', [("Doctor's Car", 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1089', '士官', 198, '欧宝1932年型汽车（Kadett），圆角驾驶室与拱形梁架沿用通用普利茅斯形式。', [('Kadett', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1090', '格鲁斯', 200, '梅赛德斯-奔驰20世纪30年代的昂贵轿车（Grosser），以宽敞车身与弧线挡泥板凸显身价（图21.15）。', [('Grosser', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1091', '梅赛德斯', 200, '戴姆勒20世纪初推出的轻小赛车（Mercedes），威廉·迈巴赫参与设计。', [('Mercedes', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1092', '西斯卡悬臂钢管椅', 262, '布劳耶设计的悬臂钢管椅，与瓦西里椅同为包豪斯家具代表作。', [], {'work_kind': '其他'})

# term
D('term', 'trm-0605', '新写实主义', 164, '1920年代德国的理性审美观念（Neue Sachlichkeit），强调简约形式，为进步艺术、设计与建筑的标志性理念。', [('Neue Sachlichkeit', 'en', '外文')], {'term_kind': '概念'})
D('term', 'trm-0606', '新版式', 158, '1920年代版式革新主张，强调无衬线字体与功能化排版，以莫霍利与奇肖尔德为代表。', [], {'term_kind': '概念'})

# place
D('place', 'plc-0111', '柏林', 292, '德国首都，理性主义新建筑的展示窗口，包豪斯末期迁此。', [('Berlin', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0112', '法兰克福', 276, '德国城市，新法兰克福规划与标准化住宅项目的所在地。', [('Frankfurt', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0113', '斯图加特', 276, '德国城市，艺术学院与魏森霍夫住宅展所在地。', [('Stuttgart', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0114', '哈雷', 284, '德国城市，哈雷艺术和设计学院所在地。', [('Halle', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0115', '莱比锡', 232, '德国城市，康汀·马修灯具公司所在地，1929年包豪斯展览举办地。', [('Leipzig', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0116', '曼海姆', 200, '德国城市，与斯图加特同为梅赛德斯-奔驰昂贵产品的产地。', [('Mannheim', 'en', '外文')], {'place_kind': '城'})

# event
D('event', 'evt-0071', '无装饰的形式', 164, '1924年德意志制造联盟举办的展览（Form ohne Ornament），展品无论机器或手工生产均无装饰。', [('Form ohne Ornament', 'en', '外文')], {'event_kind': '其他', 'occurred_at': {'from': 1924, 'to': 1924}})
D('event', 'evt-0072', '德意志制造联盟家用标准化家具大赛', 272, '1931年举办，包豪斯学生以精密结构绘图技巧获奖。', [], {'event_kind': '其他', 'occurred_at': {'from': 1931, 'to': 1931}})

# architecture
D('architecture', 'ach-0074', '包豪斯校舍', 224, '格罗皮乌斯设计、德绍市政府出资，1926年完工；功能分区以走廊通道划分，工作室翼面覆玻璃幕墙（图21.16）。',
  [], {'site_ref': 'plc-0109', 'footprint_area': None, 'storey_count': None, 'function_primary': '教育', 'condition': '存',
       'construction_phases': [{'period': {'from': 1926, 'to': 1926}, 'change_kind': '始建',
                                'sponsor_ref': 'ins-0367', 'evidence_ref': 'unresolved: 源文未载'}]})
D('architecture', 'ach-0075', '布里茨住宅', 294, '陶特设计的大型马蹄形环状住宅群，柏林，由开放式公共绿地围绕，为工薪阶层提供廉价都市住宅。',
  [], {'site_ref': 'plc-0111', 'footprint_area': None, 'storey_count': None, 'function_primary': '居住', 'condition': '存',
       'construction_phases': [{'period': {'from': None, 'to': None}, 'change_kind': '始建',
                                'sponsor_ref': 'ins-0362', 'evidence_ref': 'unresolved: 源文未载具体年份'}]})
D('architecture', 'ach-0076', '托腾住宅', 260, '格罗皮乌斯在德绍完成的标准化组件住宅项目，倡导廉价高效住宅模式，然存在结构问题。',
  [('Törten housing', 'en', '外文')], {'site_ref': 'plc-0109', 'footprint_area': None, 'storey_count': None, 'function_primary': '居住', 'condition': '存',
       'construction_phases': [{'period': {'from': None, 'to': None}, 'change_kind': '始建',
                                'sponsor_ref': 'unresolved: 源文未载营建主体', 'evidence_ref': 'unresolved: 源文未载具体年份'}]})

# duplicates
DUP('person', 'per-1233', '威廉·华根菲尔德', 172, 'per-1233')
DUP('place', 'plc-0092', '莫斯科', 266, 'plc-0092')
DUP('place', 'plc-0088', '维也纳', 188, 'plc-0088')
DUP('person', 'per-0195', '亨利·福特', 186, 'per-0195')
DUP('person', 'per-1008', '恩斯特·诺伊曼-尼安德', 188, 'per-1008')
DUP('person', 'per-0995', '威廉·迈巴赫', 200, 'per-0995')

with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('wrote', len(rows), '->', OUT)
