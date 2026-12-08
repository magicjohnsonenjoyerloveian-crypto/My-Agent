#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第24章 J 批：665–729 行（希腊：政治 / 工业化 / 广告与旅游海报）"""
from mkdec import emit

SRC = '02-sources/2026-margolin-world-design-history-ii/第24章西欧与南欧/full24.md'

rows = [
    # 行 667 韦尼泽洛斯
    (667, 'person', '埃莱夫塞里奥斯·韦尼泽洛斯', 'Eleuthérios Venizelos',
     '希腊政治家，1909年政变后上台，推动宪法改革与经济发展、主持国家经济部成立并禁止童工；带领希腊在巴尔干战争中扩张领土。', {}),
    (667, 'institution', '奥斯曼帝国', 'Ottoman Empire',
     '1897年击败克里特岛希腊军队的帝国；源文以其作为希腊重整军备与国民经济的直接动因。',
     {'institution_kind': '官署'}),
    (667, 'institution', '青年土耳其党', 'Young Turks',
     '奥斯曼帝国的改革派政治运动，其反叛与韦尼泽洛斯上台的时间相近，构成希腊政治转折的区域背景。',
     {'institution_kind': '其他'}),
    # 行 669 士麦那与共和
    (669, 'place', '士麦那', 'Smyrna',
     '小亚细亚港口城市（旧称 Izmir），1922年大火使大批难民涌入希腊，带来多元手工业劳动力并推动工业化（另见亚戈的论述）。',
     {'place_kind': '城', 'label_alt_extra': ['伊兹密尔']}),
    (671, 'person', '乔治二世', 'George II',
     '希腊前国王，1935年军事政变后讽刺性地重新夺回皇位；1936年默许梅塔克萨斯暂停宪法关键条款。', {}),
    (669, 'person', '阿塔图尔克', 'Ataturk',
     '土耳其共和国缔造者；1930年希腊与其政府签署友好条约。', {}),
    # 行 673 梅塔克萨斯
    (673, 'person', '伊万尼斯·梅塔克萨斯', 'Ioannis Metaxas',
     '希腊右翼将军，1936年任总理并说服国王暂停宪法关键条款，建立独裁统治至1941年去世；以「第三希腊文明」重构民族主义愿景。', {}),
    (673, 'term', '第三希腊文明', 'Third Hellenic Civilization',
     '梅塔克萨斯提出的民族主义愿景，把古希腊（尤其斯巴达）的价值观与中世纪拜占庭帝国的价值观结合。',
     {'term_kind': '概念'}),
    # 行 675 EON
    (675, 'institution', '国家青年组织', 'Ethniki Organosis Neolaeas',
     '简称 EON，梅塔克萨斯仿墨索里尼与希特勒建立的国家青年组织，仅存4年，成员有制服与旗帜，标志为希腊双头斧与桂冠、皇冠。',
     {'institution_kind': '其他', 'label_alt_extra': ['EON']}),
    # 行 679 亚戈的论点
    (679, 'person', '阿耳特弥斯·亚戈', 'Artemis Yagou',
     '希腊设计史学者，认为士麦那灾难带来的150万难民推动工业化与资本主义扩张，并著有《脆弱的创新：希腊设计史》。', {}),
    # 行 682 希腊产品常设展
    (682, 'event', '希腊产品常设展', 'Permanent Exhibition of Greek Products',
     '1922—1938年在雅典举办的常设展览，是国家工业发展努力的一部分；其目录封面由迪米特里亚迪斯设计（图24.32）。',
     {'event_kind': '其他', 'occurred_at': {'from': 1922, 'to': 1938}}),
    (682, 'person', '弗基昂·迪米特里亚迪斯', 'Fokion Dimitriadis',
     '希腊设计师，1938年希腊产品常设展目录封面的作者（图24.32）。', {}),
    # 行 686 冶金与钢家具
    (686, 'institution', '宇宙', 'Kosmos',
     '塞萨洛尼基的冶金公司，制作希腊语与法语双语产品目录，含咖啡与茶杯、炊具及其他家居用品插图。',
     {'institution_kind': '其他'}),
    (686, 'institution', '忒弥斯', 'Thermis',
     '希腊钢制家具、炉子及家用物品制造商，制作广告传单；其金属家具无法与主导市场的木制家具竞争，主要用于办公室、医院与学校。',
     {'institution_kind': '其他'}),
    (686, 'place', '塞萨洛尼基', 'Thessaloniki',
     '希腊北部城市，宇宙冶金公司所在地；源文以其说明希腊工业企业的地理分布。', {'place_kind': '城'}),
    # 行 690 屈塔希亚陶器
    (690, 'institution', '“屈塔希亚”', 'Kioutacheia',
     '希腊陶器企业，声称其陶瓷保持传统希腊艺术形式，以「希腊特色」唤起民族主义购买冲动。',
     {'institution_kind': '其他'}),
    # 行 692 埃尔维拉
    (692, 'institution', '“埃尔维拉”', 'Elvira',
     '制造无线电设备的希腊公司，因缺少工程师、技术人员与专家而难以找到能干员工，是希腊工业化人才短缺的例证。',
     {'institution_kind': '其他'}),
    # 行 694 斯维塔蒂斯学校
    (694, 'institution', '斯维塔蒂斯工艺美术学校', 'Sivitanidios School of Arts and Crafts',
     '1926年依斯维塔蒂斯兄弟遗产在雅典成立、1929/1930学年开办的工艺学校，以法国国立工艺美术学院为范本，由国家经济部管理，为工业化培养技工。',
     {'institution_kind': '书院'}),
    (694, 'institution', '法国国立工艺美术学院', 'École Nationale Supérieure d’Arts et Métiers',
     '1780年成立的法国国立工艺学院，以力学与工业化为办学重点，是斯维塔蒂斯学校的直接范本。',
     {'institution_kind': '书院'}),
    (694, 'institution', '雅典国家技术大学', 'National Technical University of Athens',
     '雅典的工科大学，其代表进入斯维塔蒂斯工艺美术学校董事会。', {'institution_kind': '书院'}),
    (694, 'institution', '希腊工业家和手工艺联合会', 'Federation of Greek Industrialists and Handicrafts',
     '希腊工业与手工业的行业组织，其代表为斯维塔蒂斯学校董事会成员，使学校与产业需求相衔接。',
     {'institution_kind': '其他'}),
    # 行 696 《工作》
    (696, 'work', '《工作》', 'Erga',
     '希腊杂志，反驳反工业化观点，秉持对技术教育与手工工作价值的强烈认同，鼓励读者在儿童中培养动手热情。',
     {'work_kind': '其他'}),
    # 行 704 广告的起点
    (704, 'person', '玛丽亚·尼古拉斯', 'Maria Nicholas',
     '希腊广告史研究者，其硕士论文《二十世纪希腊广告史》是源文研究这一时期希腊广告与商业艺术的主要信息来源。', {}),
    (704, 'institution', '朗布罗普洛斯兄弟', 'Lambropoulos Brothers',
     '雅典百货公司，1924年其整版报纸广告由大幅图像与底部一条文案线构成，为希腊报纸界首例。',
     {'institution_kind': '其他'}),
    # 行 712 卡赞扎基斯-斯波拉凯斯
    (712, 'institution', '卡赞扎基斯-斯波拉凯斯', 'Kastanakis-Spachis',
     '希腊最早的广告与商业艺术工作室之一，客户包括帕帕斯查特斯烟草公司；其设计最接近现代法国海报与德国 sachplakat 两种取向。',
     {'institution_kind': '其他'}),
    (712, 'person', '尼可斯·卡赞扎基斯', 'Nikos Kastanakis',
     '希腊广告与商业艺术工作室卡赞扎基斯-斯波拉凯斯的主要成员，为帕帕斯查特斯烟草公司设计第一批现代风格海报。', {}),
    (712, 'person', 'A. 斯波拉凯斯', 'A. Spachis',
     '希腊广告与商业艺术工作室卡赞扎基斯-斯波拉凯斯的另一主要成员。', {}),
    (712, 'institution', '帕帕斯查特斯', 'Papastratos',
     '希腊烟草公司，卡赞扎基斯-斯波拉凯斯工作室为其以不同现代风格设计第一批海报（图24.33）。',
     {'institution_kind': '其他'}),
    # 行 714 GEO
    (714, 'institution', 'GEO', '',
     '希腊早期广告公司，1919年由画家兼雕刻家西奥多洛保罗斯创办；他是最早用四色印刷技术印海报的艺术家之一。',
     {'institution_kind': '其他'}),
    (714, 'person', '艾格拉斯·西奥多洛保罗斯', 'Aggelos Theodoropoulos',
     '希腊画家与雕刻家（1883—1965），1919年创办 GEO 广告公司，并为雅典报纸绘制讽刺漫画。', {}),
    # 行 716 客户（柯达已有 trm-0472 术语卡，源文此处仅为客户提及，不重复建卡）
    (716, 'institution', '歌手', 'Singer',
     '缝纫机公司（通译胜家），是希腊广告公司分销的进口产品之一。',
     {'institution_kind': '其他', 'label_alt_extra': ['胜家缝纫机公司']}),
    # 行 718 广告公司群
    (718, 'person', '科斯塔斯·科加斯', 'Kostas Kotzias',
     '希腊广告人，1927年创办「格瑞克」商业艺术工作室。', {}),
    (718, 'institution', '“格瑞克”', 'Greka',
     '科加斯1927年创办的希腊商业艺术工作室，属1940年前雅典19家广告公司之一。',
     {'institution_kind': '其他'}),
    (718, 'person', '塞奥佐罗·塔桑蒂利斯', 'Theodoros Tsantilis',
     '希腊广告人，1927年创办「DITS」广告公司。', {}),
    (718, 'institution', '“DITS”', 'DITS',
     '塔桑蒂利斯1927年创办的希腊广告公司，与格瑞克同属20年代成立的商业艺术工作室。',
     {'institution_kind': '其他'}),
    (718, 'person', '塔索斯·巴瑞利斯', 'Tassos Bryonis',
     '希腊广告人，创办「阿尔玛」广告公司。', {}),
    (718, 'institution', '“阿尔玛”', 'Alma',
     '巴瑞利斯创办的希腊广告公司，是20年代雅典广告业扩张的一部分。', {'institution_kind': '其他'}),
    (718, 'person', '塔基斯·西奥多洛保罗斯', 'Takis Theofilopoulos',
     '希腊广告人，与特洛安诺斯共同创办「梅涅特」广告公司。', {}),
    (718, 'person', '艾格拉斯·特洛安诺斯', 'Aggelos Troianos',
     '希腊广告人，与塔基斯·西奥多洛保罗斯共同创办「梅涅特」。', {}),
    (718, 'institution', '“梅涅特”', 'Menetor',
     '希腊广告公司，由塔基斯·西奥多洛保罗斯与特洛安诺斯创办。', {'institution_kind': '其他'}),
    (718, 'person', '米诺斯·西米尼迪斯', 'Minos Symeonidis',
     '希腊广告人，创办「米诺斯」广告公司；该公司成为希腊最大的广告公司之一。', {}),
    (718, 'institution', '“米诺斯”', 'Minos',
     '西米尼迪斯创办的希腊广告公司，在产品营销、市场调研等领域扮演先驱者角色。',
     {'institution_kind': '其他'}),
    # 行 720 自由职业海报艺术家
    (720, 'person', '帕诺思·艾拉凡提诺斯', 'Panos Aravantinos',
     '希腊画家与布景师（1884—1930），亦为自由职业广告海报作者。', {}),
    (720, 'person', '科斯塔斯·西奥罗基蒂斯', 'Kostas Theologidis',
     '希腊海报艺术家，被称为「西奥」（Theo），以自由职业身份创作广告海报。', {}),
    (720, 'person', '斯蒂芬诺斯·艾尔玛利奥提斯', 'Stephanos Almaliotis',
     '希腊海报艺术家，设计了希腊第一批海报。', {}),
    (720, 'person', '帕里克里斯·维赞提奥斯', 'Perikles Vyzantios',
     '希腊艺术家（1893—1972），为希腊国家彩票管理中心等机构创作海报。', {}),
    # 行 722 旅游与战争海报
    (722, 'institution', '希腊国家旅游局', 'Greek National Tourism Organization',
     '1927年设于新闻和旅游部下的国家机构，委托艺术家制作旅行海报以吸引外国旅客。',
     {'institution_kind': '官署'}),
    (722, 'person', '赛勒斯·波丽克罗尼埃迪', 'Celest Polychroniadi',
     '希腊为数不多的女性海报设计师之一（1904—1985），受国家旅游局邀请创作旅游海报。', {}),
    (722, 'person', '乔治斯·古纳罗伯勒斯', 'Georgios Gounaropoulos',
     '希腊画家（1889—1977），1940年设计著名海报：圣母玛利亚拥抱奔赴战场的希腊士兵（图24.34）。', {}),
    (726, 'work', '《胜利，自由：圣母与他同在》', 'Victory, Freedom. May the Virgin Be With Him',
     '古纳罗伯勒斯1940年设计的希腊抗战海报，描绘圣母拥抱奔赴战场的士兵（图24.34）。',
     {'work_kind': '图'}),
]

if __name__ == '__main__':
    raise SystemExit(emit('J', rows, src_rel=SRC, num=24))
