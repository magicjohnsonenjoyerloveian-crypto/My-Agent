#!/usr/bin/env python3
"""生成 第22章 201-389 行 裁决 JSONL。"""
import json, pathlib

OUT = pathlib.Path(__file__).with_name('decisions-22-C.jsonl')
SRC = '02-sources/2026-margolin-world-design-history-ii/第22章法国/full22.md'
rows = []
n = [0]


def D(ut, uid, label, line, text, alt=None, fields=None, state='applied', km=None):
    n[0] += 1
    d = {'candidate_id': f'cand-wdhi2-22-C-{n[0]:03d}', 'unit_type': ut, 'unit_id': uid, 'label': label,
         'label_alt': [{'value': v, 'script': s, 'kind': k} for v, s, k in (alt or [])],
         'source_file': SRC, 'line': line, 'quote': '', 'summary': text, 'card_fields': fields or {},
         'decision': {'status': 'approved', 'reason': '源文述及该实体，语义判为' + ut,
                      'decided_by': 'Agent', 'decided_at': '2026-12-07'},
         'state_target': state}
    if ut == 'term':
        d['definition'] = d.pop('summary')
    if km:
        d['knowledge_match'] = km
    rows.append(d)


# persons
D('person', 'per-1442', '弗拉迪米尔·亚克维奇', 201, '俄国移民船舶建筑师；为「诺曼底」号设计两端狭窄的船体与水下球首。', [('Vladimir Yourkevitch', 'en', '外文')])
D('person', 'per-1443', '罗杰-亨利·艾斯珀特', 205, '建筑师；设计「诺曼底」号主沙龙，饰黑金挂毯与镀银玻璃板（图22.14）。', [('Roger-Henri Expert', 'en', '外文')])
D('person', 'per-1444', '毛里斯·多拉', 211, '为「诺曼底」号主沙龙制作锡质花瓶的设计师。', [])
D('person', 'per-1445', '让·M.罗思柴尔德', 211, '为「诺曼底」号主沙龙设计制作家具。', [])
D('person', 'per-1446', '鲍里斯·艾芬', 217, '苏联建筑师，设计1937年巴黎展苏联展厅。', [('Boris Iofan', 'en', '外文')])
D('person', 'per-1447', '拉·穆欣娜', 217, '苏联雕塑家，作苏联展厅顶部巨型雕塑《工人和集体农场的女孩》。', [('Vera Mukhina', 'en', '外文')])
D('person', 'per-1448', '阿尔伯特·斯佩尔', 217, '希特勒的首席建筑师，设计1937年巴黎展德国展厅。', [('Albert Speer', 'en', '外文')])
D('person', 'per-1449', '乔治·巴比尔', 223, '法国插画家，战前巴黎时尚杂志的主要插图作者。', [('George Barbier', 'en', '外文')])
D('person', 'per-1450', '乔治·勒帕普', 223, '法国插画家；为《时尚》法国版绘封面至1939年，风格转向立体主义。', [('George Lepape', 'en', '外文')])
D('person', 'per-1451', '查尔斯·马丁', 223, '法国插画家；细曲线与斜角线混合，参考毕加索与莫迪利亚尼。', [('Charles Martin', 'en', '外文')])
D('person', 'per-1452', '吕西安·沃格尔', 223, '法国出版人；创办 Gazette du Bon Ton 与新闻周刊 Vu。', [('Lucien Vogel', 'en', '外文')])
D('person', 'per-1453', '埃里克·萨蒂', 223, '法国作曲家；其钢琴曲《运动和娱乐》由马丁作珍藏本插图。', [('Erik Satie', 'en', '外文')])
D('person', 'per-1454', '可可·香奈儿', 225, '法国女装设计师，勒帕普插画中的新锐设计师之一。', [('Coco Chanel', 'en', '外文')])
D('person', 'per-1455', '列昂·贝尼尼', 225, '法国插画家，擅绘新造型的男士与时髦女郎。', [('Leon Benigni', 'en', '外文')])
D('person', 'per-1456', '爱德华·赫卢兹', 225, '法国插画家。', [('Edouard Halouze', 'en', '外文')])
D('person', 'per-1457', '盖伊·阿诺克斯', 225, '法国插画家。', [('Guy Arnoux', 'en', '外文')])
D('person', 'per-1458', '爱德华·加西亚·贝尼托', 225, '西班牙插画家，活跃于法国时尚插画界。', [('Edouard Garcia Benito', 'en', '外文')])
D('person', 'per-1459', '埃尔特', 227, '插画家（Erté），为《时尚》等杂志绘时装插图。', [('Erté', 'en', '外文')])
D('person', 'per-1460', '克里斯蒂安·贝拉尔', 227, '插画家，为时尚杂志强调著名服装设计师的作品。', [('Christian Bérard', 'en', '外文')])
D('person', 'per-1461', '德里昂', 227, '插画家（Drian）。', [('Drian', 'en', '外文')])
D('person', 'per-1462', '雷内·鲍奇', 227, '插画家。', [('René Bouche', 'en', '外文')])
D('person', 'per-1463', '霍斯特·P. 霍斯特', 227, '时尚摄影师。', [('Horst P. Horst', 'en', '外文')])
D('person', 'per-1464', '雷内·朱伯', 231, '法国摄影家；初受伦格-帕契影响，后与布歇搭档制作报道。', [('René Zuber', 'en', '外文')])
D('person', 'per-1465', '阿尔伯特·伦格-帕契', 231, '德国摄影家，以连续排列、轮廓清晰的照片著称。', [('Albert Renger-Patzsch', 'en', '外文')])
D('person', 'per-1466', '皮埃尔·布歇', 231, '法国摄影家；关注构成主义摄影与「新视角」，为《工艺美术图形》作摄影封面。', [('Pierre Boucher', 'en', '外文')])
D('person', 'per-1467', '弗朗索瓦·科勒', 233, '商业与工业摄影师；客户包括克里斯托夫勒、爱马仕与科蒂。', [('François Kollar', 'en', '外文')])
D('person', 'per-1468', '罗杰·帕瑞', 233, '广告摄影家。', [('Roger Parry', 'en', '外文')])
D('person', 'per-1469', '弗洛伦斯·亨利', 233, '莫霍利-纳吉在包豪斯的前学生，从事广告摄影。', [('Florence Henri', 'en', '外文')])
D('person', 'per-1470', '安德烈·维哥诺', 233, '广告摄影家；为佩鲁贾鞋所作广告混合新客观主义与超现实主义。', [('André Vigneau', 'en', '外文')])
D('person', 'per-1471', '莱奥内托·卡皮耶罗', 243, '法国海报设计师；以单一人物的动作表现产品、省略背景，影响后辈。', [('Leonetto Cappiello', 'en', '外文')])
D('person', 'per-1472', '让·迪兰', 243, '法国海报设计师，延续卡皮耶罗风格。', [("Jean d'Ylen", 'en', '外文')])
D('person', 'per-1473', '亨利·勒·莫尼耶', 243, '法国海报设计师，延续卡皮耶罗风格。', [('Henri Le Monnier', 'en', '外文')])
D('person', 'per-1474', '查尔斯·卢波', 243, '瑞士艺术家、海报设计师；以圣·拉斐尔奎宁水系列海报著称。', [('Charles Loupot', 'en', '外文')])
D('person', 'per-1475', '约瑟芬·贝克', 264, '黑人舞蹈家与歌手，1925年巴黎音乐厅最流行的表演者，柯林为其作海报。', [('Josephine Baker', 'en', '外文')])
D('person', 'per-1476', '丽莎·邓肯', 264, '音乐厅演员，柯林为其作海报。', [])
D('person', 'per-1477', '达米娅', 264, '音乐厅演员，柯林为其作海报。', [])
D('person', 'per-1478', '蜜丝婷瑰', 264, '法国流行歌唱家，盖斯曼多为其作海报。', [('Mistinguett', 'en', '外文')])
D('person', 'per-1479', '查尔斯·盖斯曼', 264, '海报设计师；为蜜丝婷瑰作海报，并设计其道具与礼服。', [('Charles Gesmar', 'en', '外文')])
D('person', 'per-1480', '伯纳德·威勒摩特', 266, '柯林学校出身的海报设计师，为下一代重要海报艺术家。', [('Bernard Villemot', 'en', '外文')])
D('person', 'per-1481', '赫伯特·勒平', 266, '瑞士海报设计师，柯林学校出身。', [('Herbert Leupin', 'en', '外文')])
D('person', 'per-1482', '雷蒙德·萨维那', 266, '卡桑德拉学校出身的海报设计师。', [('Raymond Savignac', 'en', '外文')])
D('person', 'per-1483', '本杰明·拉比耶', 272, '多产插图画家；设计「微笑奶牛」与「鲸鱼盐」商标（图22.19）。', [('Benjamin Rabier', 'en', '外文')])
D('person', 'per-1484', '乔治·佩尼奥', 281, '佩尼奥造字厂领导者；生产格拉塞、奥里奥尔等新艺术风格字体。', [('Georges Peignot', 'en', '外文')])
D('person', 'per-1485', '查尔斯·佩尼奥', 281, '乔治之子，合并后领导德贝尔尼和佩尼奥公司；委托设计毕弗、钢铁、佩尼奥等字体。', [('Charles Peignot', 'en', '外文')])
D('person', 'per-1486', '马塞尔·贾诺', 287, '平面设计师；以三维字母设计「电影」体。', [('Marcel Jacno', 'en', '外文')])
D('person', 'per-1487', '马西米兰·沃克斯', 291, '排版师、美术总监与批评家；与佩尼奥合作「印刷娱乐」样本书。', [('Maximilian Vox', 'en', '外文')])
D('person', 'per-1488', '让·科克托', 291, '法国作家，为「印刷娱乐」样本书撰文。', [('Jean Cocteau', 'en', '外文')])
D('person', 'per-1489', '亚历山大·托尔梅', 293, '法国印刷商与设计批评家；1931年出版《布局的理论与实践》。', [('Alexander Tolmer', 'en', '外文')])
D('person', 'per-1490', '穆罕默德·费迈·阿迦博士', 295, '乌克兰出生的土耳其设计师（Mehemed Fehmy Agha）；将《时尚》法国版广告改为现代风格。', [('Mehemed Fehmy Agha', 'en', '外文')])
D('person', 'per-1491', '阿列克谢·布罗多维奇', 295, '俄国移民设计师；为巴黎春天、乐蓬马歇等作设计与海报，创阿瑟利亚工作室作品。', [('Alexey Brodovitch', 'en', '外文')])
D('person', 'per-1492', '谢列特', 243, '法国海报先驱，其视觉语意取向为卡皮耶罗所承、被卡桑德拉等偏离。', [('Chéret', 'en', '外文')])
D('person', 'per-1493', '布拉克', 247, '立体派画家；与毕加索早期静物绘画中的片段组合为卡桑德拉所借鉴。', [('Braque', 'en', '外文')])

# institutions
D('institution', 'ins-0427', '康泰纳仕', 225, '美国出版商，收购 Gazette du Bon Ton 并入《时尚》，1920年推出法国版。', [('Condé Nast', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0428', '奥迪恩唱片公司', 254, '唱片公司，卡吕1929年为其设计海报。', [('Odéon', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0429', '和平平面宣传事务所', 254, '卡吕1932年成立的政治海报设计事务所。', [], {'institution_kind': '其他'})
D('institution', 'ins-0430', '圣·拉斐尔', 256, '奎宁水生产商，卢波自1937年起为其设计系列海报（图22.18）。', [], {'institution_kind': '其他'})
D('institution', 'ins-0431', '克里斯托夫勒', 233, '玻璃器皿公司，科勒的广告摄影客户。', [('Christofle', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0432', '爱马仕', 233, '皮革用品制造商，科勒的广告摄影客户。', [('Hermès', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0433', '多兰社', 295, '大型国际广告公司，阿迦曾在此工作。', [], {'institution_kind': '其他'})
D('institution', 'ins-0434', '奥克斯第三区', 297, '巴黎百货公司（Aux Trois Quartiers），1928年聘布罗多维奇为其工作室工作。', [('Aux Trois Quartiers', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0435', '阿瑟利亚', 297, '奥克斯第三区的设计工作室（Athélia），涉室内、展示、印刷与广告。', [('Athélia', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0436', '德贝尔尼和佩尼奥', 281, '1923年两家字厂合并而成（Deberny et Peignot），20世纪二三十年代最重要的造字公司。', [('Deberny et Peignot', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0437', '佩尼奥造字厂', 281, '19世纪90年代在乔治·佩尼奥领导下生产新艺术风格字体的造字厂。', [], {'institution_kind': '其他'})
D('institution', 'ins-0438', '微笑奶牛', 272, '1921年起以戴奶酪耳坠的微笑奶牛为商标的奶酪公司，商标与公司同名。', [], {'institution_kind': '其他'})
D('institution', 'ins-0439', '普吕尼耶', 297, '巴黎海鲜餐厅，布罗多维奇为其创作装饰墙面。', [], {'institution_kind': '其他'})

# works
D('work', 'wrk-1181', '《运动与娱乐》', 223, '萨蒂1923年出版的钢琴曲，马丁作珍藏本插图（彩图13）。', [], {'work_kind': '其他'})
D('work', 'wrk-1182', '《工人和集体农场的女孩》', 217, '穆欣娜所作巨型雕塑，置于1937年巴黎展苏联展厅顶部。', [], {'work_kind': '其他'})
D('work', 'wrk-1183', '《不妥协者》', 245, '巴黎报纸（L\'Intransigeant），卡桑德拉1925年为其作海报（图22.16）。', [("L'Intransigeant", 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1184', '《为了国家裁军》', 254, '卡吕1932年所作政治海报，采用维哥诺照片的一部分。', [], {'work_kind': '图'})
D('work', 'wrk-1185', '《时尚》', 225, '法国版时尚杂志（Vogue），康泰纳仕1920年推出，勒帕普绘封面至1939年。', [('Vogue', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1186', '《时尚芭莎》', 233, '时装杂志（Harper\'s Bazaar），科勒为其拍摄时装照片。', [("Harper's Bazaar", 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1187', '《工艺美术图形》', 231, '法国平面设计杂志（Arts et Métiers Graphiques），1927年佩尼奥创办。', [('Arts et Métiers Graphiques', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1188', '《布局的理论与实践》', 293, '托尔梅1931年出版的著作，论现代排版与布局。', [], {'work_kind': '其他'})
D('work', 'wrk-1189', '《工艺美术工作者》', 289, '德国商业艺术杂志（Gebrauchsgraphik），为《工艺美术图形》的前辈。', [('Gebrauchsgraphik', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1190', '《工业设计史，19191990：设计的疆域》', 305, '法国现代设计通史文献之一（History of Industrial Design, 1919-1990）。', [('History of Industrial Design, 1919-1990', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1191', '《设计的现代性：革命和说服的艺术，1885—1945》', 305, '卡普兰编（Designing Modernity），论改革与说服的艺术。', [('Designing Modernity: The Arts of Reform and Persuasion, 1885-1945', 'en', '外文')], {'work_kind': '文集'})
D('work', 'wrk-1192', '《风格与设计，19191929》', 305, '韦罗内西所著（Style and Design, 1919-1929）。', [('Style and Design, 1919-1929', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1193', '《二十世纪家具设计》', 305, '申巴赫、劳斯奥瑟与戈塞尔合著（Twentieth-Century Furniture Design）。', [('Twentieth-Century Furniture Design', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1194', '《装饰的二十年代和三十年代》', 305, '巴特斯比所著（The Decorative Twenties and Thirties）。', [('The Decorative Twenties and Thirties', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1195', '《法国现代主义和装饰艺术：新艺术运动到勒·柯布西耶》', 305, '特洛伊所著（Modernism and the Decorative Arts in France），研究19世纪末至1930年代法国装饰艺术与设计。', [('Modernism and the Decorative Arts in France: Art Nouveau to Le Corbusier', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1196', '《法国装饰艺术：艺术家-装饰家协会，1900—1942》', 305, '布朗汉姆与泰斯合著，叙述艺术家-装饰家协会历史。', [('French Decorative Art: The Societé des Artistes Decorateurs, 1900-1942', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1197', '《风格派》', 305, '奥弗里所著（De Stijl），收录凡·杜斯伯格在巴黎活动的资料。', [('De Stijl', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1198', '《新精神：巴黎的纯粹主义，1918—1925》', 305, '以列所著（L\'Esprit Nouveau: Purism in Paris），论纯粹主义发展。', [("L'Esprit Nouveau: Purism in Paris, 1918-1925", 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1199', '《巴黎的达达主义》', 305, '赛诺里尔所著（Dada in Paris），为该主题主要资料来源。', [('Dada in Paris', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1200', '《鲁尔曼：装饰艺术风格的天才》', 305, '布雷昂与佩波尔编（Ruhlmann: Genius of Art Deco）。', [('Ruhlmann: Genius of Art Deco', 'en', '外文')], {'work_kind': '文集'})
D('work', 'wrk-1201', '《勒·柯布西耶，设计师：家具，1929》', 305, '德·福斯科所著（Le Corbusier, Designer: Furniture, 1929）。', [('Le Corbusier, Designer: Furniture, 1929', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1202', '《艾琳·格雷：所有感觉的建筑师》', 305, '亚当所著（Eileen Gray: Architect/Designer）。', [('Eileen Gray: Architect/Designer', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1203', '《1925年装饰艺术：巴黎展会的个人回忆》', 305, '斯嘉丽与汤利合著（Arts Décoratifs 1925）。', [('Arts Décoratifs 1925: A Personal Recollection of the Paris Exhibition', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1204', '《装饰艺术风格海报和平面设计》', 307, '德莱所著（Art Deco Posters and Graphics）。', [('Art Deco Posters and Graphics', 'en', '外文')], {'work_kind': '图'})
D('work', 'wrk-1205', '《A.M.卡桑德拉》', 307, '穆龙所著卡桑德拉专著（A.M. Cassandre）。', [('A.M. Cassandre', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1206', '《保罗·柯林：广告设计师》', 307, '威尔与雷内尔合著（Paul Colin: Affichiste）。', [('Paul Colin: Affichiste', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1207', '《布罗多维奇》', 307, '格伦德伯格所著（Brodovitch）。', [('Brodovitch', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1208', '诺曼底号', 201, '跨大西洋总公司1931年建成的大型客轮，亚克维奇设计船体，室内采装饰艺术与现代主义风格。', [], {'work_kind': '其他'})
D('work', 'wrk-1209', '法兰西号', 199, '跨大西洋总公司1927年启用的客轮，为彻底现代风格内饰的首次尝试。', [], {'work_kind': '其他'})

# terms
D('term', 'trm-0626', '新客观主义', 241, '德国1920年代的客观写实取向，法国广告摄影常与超现实主义混合使用。', [('Neue Sachlichkeit', 'en', '外文')], {'term_kind': '概念'})
D('term', 'trm-0627', '斯芬克斯', 281, '查尔斯·佩尼奥推出的实验性字体（Sphinx），具19世纪罗马粗黑体特征并添花体装饰。', [('Sphinx', 'en', '外文')], {'term_kind': '器物名'})
D('term', 'trm-0628', '毕弗', 283, '卡桑德拉为德贝尔尼和佩尼奥设计的字体（Bifur），1929年发布，为装饰艺术风格代表字体。', [('Bifur', 'en', '外文')], {'term_kind': '器物名'})

# places
D('place', 'plc-0134', '摩纳哥', 254, '卡吕为其水族馆设计海报。', [('Monaco', 'en', '外文')], {'place_kind': '区域'})
D('place', 'plc-0135', '佩鲁贾', 241, '意大利城市，其鞋类为维哥诺广告摄影的题材。', [('Perugia', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0136', '纽约', 203, '美国城市，「诺曼底」号1940年后停泊于此港。', [('New York', 'en', '外文')], {'place_kind': '城'})
D('place', 'plc-0137', '基辅', 295, '阿迦曾在此短暂就读艺术学校。', [('Kiev', 'en', '外文')], {'place_kind': '城'})

# event
D('event', 'evt-0078', '1937年展览', 215, '1937年巴黎国际博览会，法国政府出资，40余国参展，苏德展厅对峙。', [], {'event_kind': '其他', 'occurred_at': {'from': 1937, 'to': 1937}})

# duplicates
for label, line, target in [
    ('尚·杜帕', 205, 'per-1365'),
    ('毕加索', 44, 'per-0760'),
]:
    D('person', target, label, line, f'库内已有同实体卡 {target}，不重复建卡。', state='duplicate_skipped',
      km={'status': 'existing_target', 'target_refs': [target], 'notes': 'I 期已建卡'})

with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('wrote', len(rows), '->', OUT)
