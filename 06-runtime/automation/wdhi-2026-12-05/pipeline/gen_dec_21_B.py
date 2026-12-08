#!/usr/bin/env python3
"""生成 第21章 1-150 行裁决 JSONL（语义裁决来自 Agent，脚本仅序列化）。"""
import json, pathlib

OUT = pathlib.Path(__file__).with_name('decisions-21-B.jsonl')
SRC = '02-sources/2026-margolin-world-design-history-ii/第21章魏玛德国/full21.md'
rows = []
seq = [0]


def D(utype, uid, label, line, text, alt=None, fields=None, state='applied', km=None, key=None):
    seq[0] += 1
    cid = f'cand-wdhi2-21-B-{seq[0]:03d}{("-" + key) if key else ""}'
    d = {
        'candidate_id': cid,
        'unit_type': utype,
        'unit_id': uid,
        'label': label,
        'label_alt': [{'value': v, 'script': s, 'kind': k} for v, s, k in (alt or [])],
        'source_file': SRC,
        'line': line,
        'quote': '',
        'summary': text,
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
      state='duplicate_skipped',
      km={'status': 'existing_target', 'target_refs': [target], 'notes': '《世界设计史 I》已建卡'})


# ---------------- person ----------------
D('person', 'per-1203', '歌德', 9, '德国文学家、思想家，魏玛古典主义代表；源文述魏玛曾居歌德与席勒。',
  [('Goethe', 'en', '外文')])
D('person', 'per-1204', '席勒', 9, '德国诗人、剧作家；源文述其曾居于魏玛。',
  [('Schiller', 'en', '外文')])
D('person', 'per-1205', '罗伯特·博世', 19, '德国工业家、机械制造商，主张优质设计；源文述其驳斥波尔兹格贬低机械生产之言。',
  [('Robert Bosch', 'en', '外文')])
D('person', 'per-1206', '布朗诺·陶特', 25, '德国建筑师，工作者协会创建者之一、制造联盟成员；著《阿尔卑斯山的建筑》《城市的解散》。',
  [('Bruno Taut', 'en', '外文')])
D('person', 'per-1207', '保罗·史克尔巴特', 25, '德国诗人、作家；陶特所构想的玻璃圣殿以其诗歌小说为原型。',
  [('Paul Scheerbart', 'en', '外文')])
D('person', 'per-1208', '理查德·胡尔森贝克', 35, '德国达达主义者；1917年自苏黎世返柏林，将「达达」之名带回。',
  [('Richard Huelsenbeck', 'en', '外文')])
D('person', 'per-1209', '维兰特·赫兹菲尔德', 35, '德国出版人，经营马利克出版社；发行左翼出版物《新青年》。',
  [('Wieland Herzfelde', 'en', '外文')])
D('person', 'per-1210', '约翰·哈特菲尔德', 35, '原名赫尔穆特·赫兹菲尔德，德国达达派蒙太奇艺术家；以摄影蒙太奇作政治鼓动，自称「技术员」。',
  [('John Heartfield', 'en', '外文'), ('Helmut Herzfelde', 'en', '外文')])
D('person', 'per-1211', '路德维希·霍尔韦恩', 35, '德国海报设计师；哈特菲尔德早年仰慕其海报艺术。',
  [('Ludwig Hohlwein', 'en', '外文')])
D('person', 'per-1212', '劳尔·豪斯曼', 37, '德国达达派艺术家；设计达达俱乐部标志与《达达》刊头，作《塔特林在家中》。',
  [('Raoul Hausmann', 'en', '外文')])
D('person', 'per-1213', '汉娜·霍克', 37, '德国达达派蒙太奇艺术家；作《用达达牌厨刀割掉德国最后的魏玛冗余文化时代》。',
  [('Hannah Hoch', 'en', '外文')])
D('person', 'per-1214', '约翰内斯·巴德', 37, '德国达达派艺术家，达达俱乐部成员。',
  [('Johannes Baader', 'en', '外文')])
D('person', 'per-1215', '弗兰兹·荣格', 37, '德国作家，达达俱乐部成员。',
  [('Franz Jung', 'en', '外文')])
D('person', 'per-1216', '乔治·格罗兹', 37, '德国达达派画家；与哈特菲尔德合办《达达派》，后专注讽刺绘画。',
  [('George Grosz', 'en', '外文')])
D('person', 'per-1217', '塔特林', 59, '苏俄构成主义艺术家；设计第三国际纪念塔。',
  [('Tatlin', 'en', '外文')])
D('person', 'per-1218', '凡·杜斯伯格', 70, '荷兰艺术家，风格派创始人、德国构成派核心成员；办《风格》《机械》。',
  [('Theo van Doesburg', 'en', '外文')])
D('person', 'per-1219', '埃尔·李西茨基', 70, '苏俄艺术家、建筑师；设计《物象》封面与《版式形貌》宣言。',
  [('El Lissitzky', 'en', '外文')])
D('person', 'per-1220', '拉兹洛·莫霍利·纳吉', 70, '匈牙利艺术家，包豪斯教员；接管基础课与金属工作室，倡导功能性设计。',
  [('Laszlo Moholy-Nagy', 'en', '外文')])
D('person', 'per-1221', '伊利亚·爱伦堡', 72, '苏俄作家；与李西茨基合编文化杂志《物象》。',
  [('Ilya Ehrenburg', 'en', '外文')])
D('person', 'per-1222', '特里斯唐·查拉', 82, '达达主义诗人；凡·杜斯伯格曾仿其笔法作短诗。',
  [('Tristan Tzara', 'en', '外文')])
D('person', 'per-1223', '库尔特·施维特斯', 84, '德国艺术家，墨茨运动发起人；以废纸拼贴与版式设计著称，经营墨茨广告中心。',
  [('Kurt Schwitters', 'en', '外文')])
D('person', 'per-1224', '里奥奈尔·法宁格', 106, '德国艺术家，包豪斯教员；作包豪斯宣言封面木刻。',
  [('Lyonel Feininger', 'en', '外文')])
D('person', 'per-1225', '奥斯卡·施莱默', 108, '德国艺术家，包豪斯教员；1922年作包豪斯校徽，后主持剧场工作室。',
  [('Oskar Schlemmer', 'en', '外文')])
D('person', 'per-1226', '约翰内斯·伊顿', 114, '瑞士艺术家，包豪斯基础课首位主持者；信奉拜火教，后为莫霍利取代。',
  [('Johannes Itten', 'en', '外文')])
D('person', 'per-1227', '贝妮塔·奥特', 121, '包豪斯编织工作室学生；作儿童房小地毯。',
  [('Benita Otte', 'en', '外文')])
D('person', 'per-1228', '格哈德·马克斯', 123, '德国表现主义雕塑家，包豪斯教员；主持陶艺，学生作陶器。',
  [('Gerhard Marcks', 'en', '外文')])
D('person', 'per-1229', '乔格·穆赫', 125, '德国艺术家，包豪斯编织工作室形式导师；曾协助伊顿教授基础课。',
  [('Georg Muche', 'en', '外文')])
D('person', 'per-1230', '保罗·克利', 125, '瑞士画家，包豪斯教员；其基础设计课程补充伊顿的基础课。',
  [('Paul Klee', 'en', '外文')])
D('person', 'per-1231', '玛瑞安·布兰德', 132, '包豪斯金属工作室唯一女性；以几何形体设计茶壶、水罐与果盘。',
  [('Marianne Brandt', 'en', '外文')])
D('person', 'per-1232', '卡尔·雅各布·尤克尔', 134, '包豪斯学生；与华根菲尔德合作设计可移动台灯。',
  [('Karl Jacob Jucker', 'en', '外文')])
D('person', 'per-1233', '威廉·华根菲尔德', 134, '包豪斯学生；与尤克尔合作设计几何形态台灯。',
  [('Wilhelm Wagenfeld', 'en', '外文')])
D('person', 'per-1234', '阿道夫·萨默菲尔德', 136, '柏林木材商；委托格罗皮乌斯设计别墅，以回收柚木为材。',
  [('Adolf Sommerfield', 'en', '外文')])
D('person', 'per-1235', '约斯特·施密特', 141, '包豪斯教员；设计萨默菲尔德别墅的雕花外梁与室内门窗墙。',
  [('Joost Schmidt', 'en', '外文')])
D('person', 'per-1236', '约瑟夫·亚伯斯', 141, '包豪斯成员；设计萨默菲尔德别墅的彩色玻璃画。',
  [('Josef Albers', 'en', '外文')])
D('person', 'per-1237', '马塞尔·布劳耶', 141, '匈牙利籍包豪斯学生，家具工作室；1922年作樱桃木椅，后以钢管家具著称。',
  [('Marcel Breuer', 'en', '外文')])
D('person', 'per-1238', '格里特·里特维尔德', 143, '荷兰家具设计师，倡导简约线形结构；布劳耶早期椅作受其影响。',
  [('Gerrit Rietveld', 'en', '外文')])
D('person', 'per-1239', '鲁道夫·施力希特', 66, '德国达达派艺术家；第一国际达达展悬挂其以猪头与军服并置的作品。',
  [('Rudolf Schlichter', 'en', '外文')])

# ---------------- work ----------------
D('work', 'wrk-1052', '《阿尔卑斯山的建筑》', 25, '布朗诺·陶特著作，主张重回手工业与农业生产的小型社会。',
  [('Alpine Architecture', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1053', '《城市的解散》', 25, '布朗诺·陶特著作，与《阿尔卑斯山的建筑》同为反城市、重归小型社会的构想。',
  [('The Dissolution of Cities', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1054', '《新青年》', 35, '马利克出版社发行的首份政治性报纸，被查禁前共出两期。',
  [('Neue Jugend', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1055', '《达达俱乐部计划书》', 40, '劳尔·豪斯曼1918年为达达俱乐部所作章程设计，以锯齿状散乱文字为标志（图21.01）。',
  [], {'work_kind': '其他'})
D('work', 'wrk-1056', '《达达》', 45, '1919年由豪斯曼设计的达达派刊物（Der Dada）。',
  [('Der Dada', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1057', '《达达派》', 45, '哈特菲尔德与格罗兹设计的刊物（Dadaco），为《达达》的设计参考对象。',
  [('Dadaco', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1058', '《日报》', 47, '资产阶级主流报纸，达达派蒙太奇原始图像来源之一。',
  [], {'work_kind': '其他'})
D('work', 'wrk-1059', '《柏林画报》', 47, '德国画报周刊（Berliner Illustrirte Zeitung），达达派蒙太奇图像来源。',
  [('Berliner Illustrirte Zeitung', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1060', '《人人足球》', 49, '1919年马利克出版社发行的政治报纸，哈特菲尔德设计封面并试作图像排版。',
  [('Jedermann sein eigner Fussball', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1061', '《塔特林在家中》', 59, '豪斯曼1920年蒙太奇作品，描绘机械大脑男子，名指艺术家塔特林（图21.03）。',
  [('Tatlin at Home', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1062', '《达达征服者》', 61, '豪斯曼的蒙太奇作品，与《达达影院》同具神秘色彩。',
  [('Dada siegt', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1063', '《达达影院》', 61, '豪斯曼的蒙太奇作品，与《达达征服者》风格相近。',
  [('Dada Cino', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1064', '《用达达牌厨刀割掉德国最后的魏玛冗余文化时代》', 61, '汉娜·霍克的大型蒙太奇作品，拼合威廉二世政权、军队与魏玛共和国各色人物图像。',
  [('Schnitt mit dem Kuchenmesser Dada durch die letzte Weimarer Bierbauchkulturepoche Deutschlands', 'en', '外文')], {'work_kind': '图'})
D('work', 'wrk-1065', '《风格》', 70, '凡·杜斯伯格创办的风格派杂志（De Stijl）。',
  [('De Stijl', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1066', '《物象》', 72, '李西茨基与爱伦堡合编的文化杂志（Veshch），旨在沟通欧洲与苏俄艺术家。',
  [('Veshch', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1067', '《机械》', 82, '凡·杜斯伯格1922至1923年出版四期的杂志（Mecano）。',
  [('Mecano', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1068', '《版式形貌》', 86, '李西茨基的短篇宣言，刊于《墨茨》第四期，论印刷经济与版式表达。',
  [('Topography of Typography', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1069', '《包豪斯宣言》', 111, '格罗皮乌斯撰写的包豪斯成立宣言，封面为法宁格所作社会主义大教堂木刻（图21.07）。',
  [], {'work_kind': '其他'})
D('work', 'wrk-1070', '第三国际纪念塔', 59, '塔特林设计的构成主义纪念塔方案，源文以之指认塔特林身份。',
  [], {'work_kind': '其他'})
D('work', 'wrk-1071', '台灯', 139, '尤克尔与华根菲尔德1924年设计的包豪斯台灯，环形底座、管状灯柱与半球灯罩（图21.10）。',
  [], {'work_kind': '其他'})
D('work', 'wrk-1072', '儿童房小地毯', 128, '贝妮塔·奥特1923年编织的地毯，展现纤维、色彩与质感的对比（图21.09）。',
  [], {'work_kind': '其他'})

# ---------------- institution ----------------
D('institution', 'ins-0335', '社会民主党', 7, '德国政党，1918年11月宣布德国为共和国并主导新宪法制定。',
  [], {'institution_kind': '其他'})
D('institution', 'ins-0336', '共产党', 11, '1919年成立的德国共产党，党内显现明显左倾主义。',
  [], {'institution_kind': '其他'})
D('institution', 'ins-0337', '马利克出版社', 35, '柏林左翼出版社，发行《新青年》《人人足球》等政治出版物。',
  [('Malik Verlag', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0338', '慕尼黑工艺美术学院', 35, '哈特菲尔德学习商业艺术之所。',
  [], {'institution_kind': '其他'})
D('institution', 'ins-0339', '达达俱乐部', 37, '柏林达达派团体，以该名义在画廊与剧场开展表演与朗读。',
  [], {'institution_kind': '其他'})
D('institution', 'ins-0340', '范迪门画廊', 80, '柏林画廊，1922年举办第一届俄罗斯博览会。',
  [], {'institution_kind': '其他'})
D('institution', 'ins-0341', '墨茨广告中心', 94, '施维特斯在汉诺威经营的广告设计机构，承接百利金等客户。',
  [], {'institution_kind': '其他'})
D('institution', 'ins-0342', '百利金', 94, '汉诺威墨水及相关产品制造品牌，施维特斯为其设计广告。',
  [('Pelikan', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0343', '魏玛工艺美术学校', 104, '包豪斯沿用其校舍与部分教员，前身为凡·德·维尔德设计。',
  [], {'institution_kind': '其他'})
D('institution', 'ins-0344', '图林根政府', 150, '包豪斯办校资金的支持者，施压格罗皮乌斯展示办学成果。',
  [], {'institution_kind': '官署'})

# ---------------- term ----------------
D('term', 'trm-0600', '达达主义', 31, '一战期间兴起的反艺术运动，以蒙太奇、拼贴与荒诞表演攻击既有艺术与政治秩序。',
  [], {'term_kind': '概念'})
D('term', 'trm-0601', '蒙太奇', 47, '收集并重新排列图像碎片以赋予新内涵的技术，达达派视之为具反抗性的手段。',
  [], {'term_kind': '概念'})
D('term', 'trm-0602', '风格派', 82, '荷兰艺术运动，凡·杜斯伯格创办，以直线框架与三原色为标志。',
  [('De Stijl', 'en', '外文')], {'term_kind': '概念'})
D('term', 'trm-0603', '拜火教', 130, '伊顿所信奉的宗教（Mazdaznan），其教义影响包豪斯师生生活。',
  [('Mazdaznan', 'en', '外文')], {'term_kind': '其他'})
D('term', 'trm-0604', '墨茨', 84, '施维特斯在汉诺威发起的单人艺术运动（Merz），取德语「商业」一词末四字母。',
  [('Merz', 'en', '外文')], {'term_kind': '概念'})

# ---------------- place ----------------
D('place', 'plc-0104', '魏玛', 9, '德国小城，国民议会于此制定新宪法，包豪斯设于此。',
  [('Weimar', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0105', '巴伐利亚', 7, '德国南部区域，一战后出现新生苏维埃共和团体。',
  [('Bavaria', 'en', '外文')], {'place_kind': '区域'})
D('place', 'plc-0106', '柯尼斯堡', 23, '东普鲁士城市，设有铁路工厂，格罗皮乌斯曾为其设计机车车身与车厢内饰。',
  [('Konigsberg', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0107', '苏黎世', 33, '瑞士城市，达达主义者常于伏尔泰酒馆组织抗议活动。',
  [('Zurich', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0108', '卡尔斯鲁厄', 94, '德国城市，丹默斯托克住宅展览会所在地。',
  [('Karlsruhe', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0109', '德绍', 136, '德国城市，1927年包豪斯迁此。',
  [('Dessau', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0110', '汉诺威', 84, '德国城市，施维特斯于此发起墨茨运动并经营广告中心，百利金设于此。',
  [('Hanover', 'en', '外文')], {'place_kind': '城'})

# ---------------- event ----------------
D('event', 'evt-0066', '科隆博览会', 17, '1914年科隆博览会，制造联盟内穆特休斯与凡·德·威尔德就标准化展开争论。',
  [], {'event_kind': '其他', 'occurred_at': {'from': 1914, 'to': 1914}})
D('event', 'evt-0067', '新法兰克福博览会', 27, '1921年由联盟之家主办，仿效战前同类博览会推动优质产品设计。',
  [], {'event_kind': '其他', 'occurred_at': {'from': 1921, 'to': 1921}})
D('event', 'evt-0068', '第一国际达达展', 66, '1920年柏林达达派的顶点展览，展出画作、物品与标识。',
  [('First International Dada Fair', 'en', '外文')], {'event_kind': '其他', 'occurred_at': {'from': 1920, 'to': 1920}})
D('event', 'evt-0069', '第一届俄罗斯博览会', 80, '1922年于柏林范迪门画廊举办，李西茨基为其设计封面。',
  [('First Russian Exhibition', 'en', '外文')], {'event_kind': '其他', 'occurred_at': {'from': 1922, 'to': 1922}})
D('event', 'evt-0070', '包豪斯展会', 148, '1923年包豪斯办学成果展，霍恩街住宅为此设计建造。',
  [], {'event_kind': '其他', 'occurred_at': {'from': 1923, 'to': 1923}})

# ---------------- architecture ----------------
D('architecture', 'ach-0073', '霍恩街住宅', 148, '1923年包豪斯展会所建样板住宅，位于魏玛，集中展示各工作室家具与设计。',
  [('Haus am Horn', 'en', '外文')],
  {'site_ref': 'plc-0104', 'footprint_area': None, 'storey_count': None,
   'function_primary': '居住', 'condition': '存',
   'construction_phases': [{'period': {'from': 1923, 'to': 1923}, 'change_kind': '始建',
                            'sponsor_ref': 'unresolved: 源文未载营建主体',
                            'evidence_ref': 'unresolved: 源文未载'}]})

# ---------------- polity ----------------
D('polity', 'pol-0042', '魏玛共和国', 11, '1919至1933年德国共和政体；源文述其内部充斥左右翼极端组织，1933年希特勒上台告终。',
  [], {'authority_bearer_refs': ['unresolved: 源文未载具体统治主体'], 'legitimation': '未载'})

# ---------------- duplicate_skipped ----------------
DUP('person', 'per-0684', '威廉二世', 7, 'per-0684')
DUP('person', 'per-1000', '汉斯·波尔兹格', 19, 'per-1000')
DUP('person', 'per-0132', '沃尔特·格罗皮乌斯', 23, 'per-0132')
DUP('person', 'per-1030', '弗雷德里克·温斯洛·泰勒', 27, 'per-1030')
DUP('person', 'per-1122', '雨果·鲍尔', 43, 'per-1122')
DUP('person', 'per-1065', '瓦西里·康定斯基', 125, 'per-1065')
DUP('institution', 'ins-0122', '德意志制造联盟', 17, 'ins-0122')
DUP('institution', 'ins-0018', '包豪斯', 23, 'ins-0018')
DUP('institution', 'ins-0212', '通用电气公司', 23, 'ins-0212')
DUP('work', 'wrk-0780', '伏尔泰酒馆', 33, 'wrk-0780')
DUP('work', 'wrk-0781', '达达', 45, 'wrk-0781')
DUP('term', 'trm-0599', '构成主义', 70, 'trm-0599')

with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('wrote', len(rows), '->', OUT)
