#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第23章 英国 · 批次 A（行 3–53：帝国营销管理局海报 / 室内设计状况 / 皮克与伦敦地铁）

语义由 Agent 给定，本脚本只做序列化 + label⊂源行 断言。
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / '02-sources/2026-margolin-world-design-history-ii/第23章英国/full23.md'
OUT = Path(__file__).resolve().parent / 'decisions-23-A.jsonl'
BATCH = 'A'
SRCF = '02-sources/2026-margolin-world-design-history-ii/第23章英国/full23.md'

START = {'person': 1494, 'work': 1210, 'institution': 440, 'term': 629,
         'event': 79, 'place': 138, 'architecture': 83, 'family': 9, 'polity': 43}
PREFIX = {'person': 'per', 'work': 'wrk', 'institution': 'ins', 'term': 'trm',
          'event': 'evt', 'place': 'plc', 'architecture': 'ach', 'family': 'fam',
          'polity': 'pol'}

lines = SRC.read_text(encoding='utf-8').splitlines()

# (line, type, label, alt(en), summary, extra)
D = [
 (3, 'person', '史蒂芬·塔伦茨', 'Stephen Tallents', '帝国营销管理局局长，被视为英国公共关系创始人；主持逾600幅海报的多媒介宣传活动并设立影视部。', {}),
 (3, 'institution', '营销管理局', 'Empire Marketing Board', '英国政府1926—1933年设立的殖民地商品推广机构；以报纸、橱窗、广播、展览、电影与户外海报宣传，海报逾600幅。', {'institution_kind': '官署', 'label_alt_extra': ['帝国营销管理局']}),
 (3, 'person', '约翰·格里尔逊', 'John Grierson', '帝国营销管理局影视部负责人；开创纪录电影的某种新形式。', {}),
 (5, 'person', '威廉·克洛福德', 'William Crawford', '英国广告代理商行业领导者之一；主持公众委员会工作，任营销管理局顾问。', {}),
 (5, 'institution', '伦敦地铁系统', 'London Underground', '英国伦敦的城市轨道交通运输系统；弗兰克·皮克在此发起系统的广告与设计管理。', {'institution_kind': '其他'}),
 (7, 'person', '巴格斯大夫·布拉泽斯', 'Beggarstaff Brothers', '威廉·尼科尔森与詹姆斯·普瑞德1894—1899年合作从事平面与招贴设计时共用的笔名。', {'label_alt_extra': ['Beggarstaff Brothers']}),
 (7, 'person', '威廉·尼科尔森', 'William Nicholson', '英国招贴艺术家、插画家与平面设计家；与普瑞德共用「巴格斯大夫·布拉泽斯」笔名。', {}),
 (7, 'person', '詹姆斯·普瑞德', 'James Pryde', '英国艺术家；与尼科尔森共用「巴格斯大夫·布拉泽斯」笔名从事平面与招贴设计。', {}),
 (7, 'person', '杰拉尔德·普赖斯', 'Gerald Spencer Pryse', '英国海报艺术家；帝国营销管理局海报创作的主要作者之一。', {}),
 (7, 'person', '胡瑞德·泰勒', 'Fred Taylor', '英国海报艺术家；帝国营销管理局及铁路、地铁招贴作者之一。', {'label_alt_extra': ['Fred Taylor']}),
 (7, 'person', '弗兰克·纽伯德', 'Frank Newbould', '英国海报艺术家；帝国营销管理局海报作者之一。', {}),
 (7, 'person', '查尔斯·皮尔斯', 'Charles Pears', '英国海报艺术家；为帝国营销管理局与伦敦地铁绘制招贴。', {}),
 (7, 'person', '巴纳德·林托特', 'E. Barnard Lintott', '英国海报艺术家；帝国营销管理局海报作者之一。', {}),
 (7, 'person', '肯尼思·D. 休史密斯', 'Kenneth D. Shoesmith', '英国海报艺术家；帝国营销管理局海报作者之一。', {}),
 (7, 'person', '艾德里安·阿林森', 'Adrian Allinson', '英国海报艺术家；帝国营销管理局海报作者之一。', {}),
 (7, 'person', '埃德加·安斯沃思', 'Edgar Ainsworth', '英国画家与商业艺术家；为帝国营销管理局、壳牌与帝国航空绘制招贴。', {}),
 (7, 'person', 'F. C. 赫里克', 'F. C. Herrick', '英国海报艺术家；亦为展览设计正式字体。', {}),
 (7, 'person', '唐纳德·吉尔', 'MacDonald Gill', '英国海报艺术家与字体设计者；早期伦敦地铁地图设计已获声誉。', {'label_alt_extra': ['MacDonald Gill']}),
 (7, 'person', '麦克莱特·考福尔', 'E. McKnight Kauffer', '美国现代平面设计师，长期在英国工作；为伦敦地铁、壳牌、帝国航空设计招贴，压抑个人风格以适应营销管理局方针。', {'label_alt_extra': ['E. McKnight Kauffer']}),
 (13, 'work', '《英格兰工业设计探索》', 'An Enquiry into Industrial Art in England', '佩夫斯纳1937年出版的英国工业设计调查，结论称九成英国工业在艺术品位上有异议。', {'work_kind': '其他', 'label_alt_extra': ['《英格兰工业艺术调查》']}),
 (13, 'person', '布鲁斯·塔尔伯特', 'Bruce Talbert', '英国19世纪设计师；与德雷瑟、莫里斯同属英国优秀设计观念的先驱。', {}),
 (15, 'institution', '工业艺术协会', 'Society of Industrial Artists', '1930年由八位设计师组建的英国设计职业团体，以设计理念与职业化对抗制造商对设计的漠视。', {'institution_kind': '行会', 'label_alt_extra': ['SIA']}),
 (15, 'person', '米尔纳·格雷', 'Milner Gray', '英国工业设计师；工业艺术协会发起人之一，1921年合伙创立「巴西特-格雷」工作室。', {}),
 (15, 'institution', '巴西特-格雷', 'Bassett-Gray', '1921年成立的伦敦第一个多功能设计工作室；业务自书籍装帧、广告扩展至包装与陶瓷。', {'institution_kind': '其他'}),
 (15, 'institution', '工业设计公司', 'Industrial Design Partnership', '1935年由「巴西特-格雷」改组而成的英国新型多功能设计工作室。', {'institution_kind': '其他'}),
 (15, 'person', '米沙·布莱克', 'Misha Black', '英国工业设计师；1930年代中期加盟工业设计公司。', {}),
 (17, 'institution', '布雷恩 & 梅菲尔公司', "E. Brain & Co.'s Mayfair", '英国茶具制造企业；米尔纳·格雷为其设计带英国传统人物与场景的茶具。', {'institution_kind': '其他'}),
 (19, 'institution', '工业设计协会', 'Design and Industries Association', '英国设计促进团体；以经常性展览与出版物提升设计水平，反对制造商对设计的漠视。', {'institution_kind': '行会', 'label_alt_extra': ['DIA']}),
 (19, 'person', '戈登·拉塞尔', 'Gordon Russell', '英国家具设计师；1929年成立戈登拉塞尔有限责任公司，由乡村工艺美术形式渐趋简化。', {}),
 (19, 'institution', '戈登拉塞尔有限责任公司', 'Gordon Russell Ltd.', '戈登·拉塞尔1929年成立的英国家具企业；承接定制家具的设计与生产。', {'institution_kind': '其他'}),
 (19, 'place', '科兹沃尔德', 'Cotswold', '英格兰中部的乡村地区；戈登·拉塞尔早期家具形式的灵感来源。', {'place_kind': '区域'}),
 (19, 'person', '恩斯特·吉姆森', 'Ernst Gimson', '英国工艺美术运动设计师；其乡村工艺形式为戈登·拉塞尔所崇拜。', {}),
 (27, 'person', 'R. D. 拉塞尔', 'R. D. Russell', '戈登·拉塞尔之兄，1903—1981；为墨菲收音机公司设计木质收音机盒。', {'label_alt_extra': ['R. D. Russell']}),
 (27, 'institution', '墨菲收音机公司', 'Murphy Radio Ltd', '英国收音机制造企业；1930年委托R. D. 拉塞尔设计木质收音机盒。', {'institution_kind': '其他'}),
 (32, 'work', '墨菲收音机盒', 'Murphy radio cabinet', 'R. D. 拉塞尔1930年为墨菲收音机公司设计的木质收音机盒；朴素外表与几何形表面。', {'work_kind': '其他'}),
 (29, 'institution', '伦敦旅客委员会', 'London Passenger Transport Board', '1933年成立，负责合并伦敦各交通系统的企业铁路、电轨与公交集团。', {'institution_kind': '官署', 'label_alt_extra': ['伦敦客运委员会']}),
 (34, 'person', 'C. R. W. 内文森', 'C. R. W. Nevinson', '英国画家；为伦敦地铁绘制目的地意象招贴，并影响考福尔的飞鸟母题。', {}),
 (34, 'person', '多萝西·伯勒斯', 'Dorothy Burroughes', '英国艺术家；为伦敦地铁绘制目的地招贴。', {}),
 (34, 'person', '雷克斯·惠斯勒', 'Rex Whistler', '英国画家与插画家；为伦敦地铁及特纳姆 & 梅森商厦绘制诙谐广告。', {}),
 (34, 'person', '多萝西·佩顿', 'Dorothy Paton', '英国艺术家，生卒不详；为伦敦地铁绘制招贴。', {}),
 (34, 'person', '贺拉斯·泰勒', 'Horace Taylor', '英国艺术家；为伦敦地铁绘制招贴。', {}),
 (34, 'person', '玛格丽特·詹姆斯', 'Margaret Calkin James', '英国艺术家；为伦敦地铁绘制招贴。', {'label_alt_extra': ['Margaret Calkin James']}),
 (34, 'work', '《动力，伦敦地铁的神经中枢》', None, '考福尔1931年设计的伦敦地铁海报；以前臂与拳头自旋转磁盘中抓取闪电的隐喻表达动力。', {'work_kind': '图'}),
 (39, 'person', '汉斯·施莱格', 'Hans Schleger', '德国设计师，后移民英国；为伦敦地铁及多家客户作平面设计。', {}),
 (45, 'person', '查尔斯·霍顿', 'Charles Holden', '英国建筑设计师；受皮克雇用设计二三十年代伦敦地铁新站。', {}),
 (45, 'architecture', '萨德伯里镇', 'Sudbury Town station', '1931年开放的伦敦地铁车站；学习北欧现代风格的砖瓦界面与玻璃片，为霍顿代表作。', {'function_primary': '交通', 'condition': '存', 'construction_phases': [{'period': {'from': 1931, 'to': 1931}, 'change_kind': '新建', 'sponsor_ref': 'ins-0441', 'evidence_ref': '行 45'}]}),
 (47, 'person', '马里恩·多恩', 'Marion Dorn', '美国纺织与地毯设计师，与丈夫考福尔在巴黎首推抽象豪华地毯；为伦敦交通车辆设计内饰织物。', {}),
 (47, 'person', '伊妮德·马克思', 'Enid Marx', '英国纺织设计师；受皮克委托为伦敦交通全部车辆设计抽象装饰织物。', {}),
 (47, 'person', '保罗·纳什', 'Paul Nash', '英国画家与设计师；为伦敦交通车辆设计内饰，并参与「第一单元」与壳牌招贴。', {}),
 (47, 'person', '玛丽安·斯特劳布', 'Marianne Straub', '英国纺织设计师；为伦敦交通车辆设计内饰织物，后任赫利俄斯首席设计师。', {}),
 (51, 'person', '亨利·贝克', 'Henry Beck', '英国工程测绘人员；1931年起设计伦敦地铁示意图，以水平、垂直与对角线重构线路。', {'label_alt_extra': ['Harry Beck']}),
 (51, 'work', '地铁示意图', 'London Underground map', '亨利·贝克1931—1933年设计的伦敦地铁示意图；淡化站点距离、以方位系统表达线路，1933年向公众引荐。', {'work_kind': '图'}),
]


def main():
    seq = dict(START)
    out = []
    errs = []
    for i, (ln, ut, label, alt, summ, extra) in enumerate(D, 1):
        raw = lines[ln - 1] if ln - 1 < len(lines) else ''
        if label not in raw:
            errs.append(f'{i} {ut} {label} 不在行 {ln}')
        uid = f"{PREFIX[ut]}-{seq[ut]:04d}"
        seq[ut] += 1
        alts = []
        if alt:
            alts.append({'value': alt, 'script': 'en', 'kind': '外文'})
        for a in extra.get('label_alt_extra', []):
            alts.append({'value': a, 'script': 'zh', 'kind': '异名'})
        cf = {k: v for k, v in extra.items() if k not in ('label_alt_extra',)}
        d = {
            'candidate_id': f'cand-wdhi2-23-{BATCH}-{i:03d}',
            'unit_type': ut,
            'unit_id': uid,
            'label': label,
            'label_alt': alts,
            'source_file': SRCF,
            'line': ln,
            'quote': '',
            'summary': summ,
            'card_fields': cf,
            'decision': {'status': 'approved', 'reason': '源文述及，建卡', 'decided_by': 'Agent', 'decided_at': '2026-12-07'},
            'state_target': 'applied',
        }
        out.append(d)

    if errs:
        print('LABEL 校验失败：')
        for e in errs:
            print(' -', e)
        return 1
    OUT.write_text('\n'.join(json.dumps(x, ensure_ascii=False) for x in out) + '\n', encoding='utf-8')
    print(f'wrote {len(out)} -> {OUT}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
