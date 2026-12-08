#!/usr/bin/env python3
"""生成 第21章 451-576 行 裁决 JSONL（正文结尾 + 参考文献综述书目）。"""
import json, pathlib

OUT = pathlib.Path(__file__).with_name('decisions-21-F.jsonl')
SRC = '02-sources/2026-margolin-world-design-history-ii/第21章魏玛德国/full21.md'
rows = []
seq = [0]


def D(utype, uid, label, line, text, alt=None, fields=None, state='applied', km=None):
    seq[0] += 1
    d = {
        'candidate_id': f'cand-wdhi2-21-F-{seq[0]:03d}',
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


def DUP(utype, label, line, target, note='本包前批已建卡'):
    D(utype, target, label, line, f'库内已有同实体卡 {target}，本处为再次提及，不重复建卡。',
      state='duplicate_skipped', km={'status': 'existing_target', 'target_refs': [target], 'notes': note})


# ---------------- 正文结尾 ----------------
D('person', 'per-1333', '威利·明岑贝格', 456, '德国共产党宣传员；创国际工人救济组织与新德国出版社，主办《工人画报》。', [('Willi Münzenberg', 'en', '外文')])
D('person', 'per-1334', '列宁', 456, '1921年要求明岑贝格组织国际支援以救济俄罗斯饥荒灾民。', [('Lenin', 'en', '外文')])
D('institution', 'ins-0396', '国际工人救济组织', 456, '明岑贝格创立的国际支援组织（Internationale Arbeiterhilfe），救济俄罗斯饥荒灾民。', [('Internationale Arbeiterhilfe', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0397', '新德国出版社', 456, '明岑贝格的出版机构（Neue Deutsche Verlag），出版《工人画报》等左翼刊物。', [('Neue Deutsche Verlag', 'en', '外文')], {'institution_kind': '其他'})
D('place', 'plc-0126', '捷克斯洛伐克', 462, '中欧国家；1939年纳粹入侵，AIZ 被迫停刊。', [('Czechoslovakia', 'en', '外文')], {'place_kind': '区域'})

D('work', 'wrk-1120', '《工人画报》', 456, '新德国出版社1924年起出版的画报周刊（Arbeiter-Illustrierte-Zeitung，简称 AIZ），面向工人读者。',
  [('Arbeiter-Illustrierte-Zeitung', 'en', '外文'), ('AIZ', 'en', '异名'), ('A/Z', 'en', '异名')], {'work_kind': '其他'})
D('work', 'wrk-1121', '《苏联画报》', 456, '明岑贝格三年前创办的左翼画报，为《工人画报》前身。', [], {'work_kind': '其他'})
D('work', 'wrk-1122', '《棍棒》', 458, '德国共产党旗下嘲讽类杂志（Der Knüppel），哈特菲尔德任编辑及设计师。', [('Der Knüppel', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1123', '《红旗》', 458, '德国共产党党报（Die Rote Fahne），哈特菲尔德为其设计选举报道与海报。', [('Die Rote Fahne', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1124', '《新俄罗斯》', 458, '杂志（Das Neue Russland），哈特菲尔德为其设计封面图片。', [('Das Neue Russland', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1125', '《超人阿道夫，吞下金子并喷出锡》', 460, '哈特菲尔德1932年 AIZ 蒙太奇，将希特勒描绘为金币脊梁的病态形象（图21.27）。',
  [('Adolf the Superman. Swallows Gold and Spouts Tin', 'en', '外文')], {'work_kind': '图'})

# ---------------- 参考文献综述（书目著作） ----------------
D('work', 'wrk-1126', '《魏玛时代的艺术和政治：新的清醒，1917—1933》', 476, '约翰·威利所著魏玛文化综述，涉艺术、建筑、设计、文学、戏剧与音乐。', [('Art and Politics in the Weimar Period: The New Sobriety, 1917-1933', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1127', '《柏林190C—1933：建筑和设计》', 476, '布登西格编辑的期刊（Berlin 1900—1933: Architecture and Design），讨论焦点集中。', [('Berlin 1900-1933: Architecture and Design', 'en', '外文')], {'work_kind': '文集'})
D('work', 'wrk-1128', '《德国设计的历史：产品设计经验，20世纪家具设计》', 476, '塞勒所著德国设计史（Design-Geschichte in Deutschland），讨论产品设计的具体问题。', [('Design-Geschichte in Deutschland', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1129', '《莉莉·赖希：设计师和建筑师》', 476, '麦奎德所作展览目录（Lilly Reich: Designer and Architect），补充魏玛时期女性建筑师的史料。', [('Lilly Reich: Designer and Architect', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1130', '《新建筑，新设计：新法兰克福/新的城市。从1926年至1933年的一本杂志》', 476, 'Hirdina 所著（Neues Bauen, Neues Gestalten），聚焦新法兰克福杂志与住宅建筑。', [('Neues Bauen, Neues Gestalten', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1131', '《魏森霍夫国际建筑展：德意志制造联盟的住宅建造实验》', 476, '基尔希所著（The Weissenhofsiedlung），研究魏森霍夫住宅实验。', [('The Weissenhofsiedlung: Experimental Housing Built for the Deutscher Werkbund', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1132', '《管理与意识：国际科学管理运动的遗产》', 476, '梅寇所著（Management and Ideology），讨论德国科学管理与效率控制。', [('Management and Ideology: The Legacy of the International Scientific Management Movement', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1133', '《德意志制造联盟：工艺美术中的政治改革》', 476, '坎贝尔所著（The German Werkbund），关注制造联盟在魏玛之后的活动。', [('The German Werkbund: The Politics of Reform in the Applied Arts', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1134', '《包豪斯：魏玛、德绍、柏林、芝加哥》', 478, '温勒所编（Bauhaus: Weimar, Dessau, Berlin, Chicago），囊括丰富图像与档案。', [('Bauhaus: Weimar, Dessau, Berlin, Chicago', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1135', '《包豪斯》', 478, '怀特佛德所著包豪斯概要（Bauhaus），重心偏向魏玛时期。', [('Bauhaus', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1136', '《包豪斯和包豪斯的人们》', 478, '纽曼编辑（Bauhaus and Bauhaus People），收录包豪斯教授及相关人员第一手资料。', [('Bauhaus and Bauhaus People', 'en', '外文')], {'work_kind': '文集'})
D('work', 'wrk-1137', '包豪斯现代社会主义', 478, '奈丁格所著（Bauhaus-Moderne im Nationalsozialismus），讨论包豪斯与纳粹时期的关系；源文书名残缺（缺后书名号并有 OCR 衍字），此处取书名前半。', [('Bauhaus-Moderne im Nationalsozialismus', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1138', '《哈雷艺术和设计学院：德国艺术史，1915—1933》', 478, 'Nauhaus 所著（Die Burg Giebichenstein），为哈雷艺校校史。', [('Die Burg Giebichenstein: Geschichte einer Deutschen Kunstschule, 1915-1933', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1139', '《黎曼学校在柏林》', 478, 'Reimann 所著（Die Reimann-Schule in Berlin），研究柏林黎曼学校。', [('Die Reimann-Schule in Berlin', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1140', '《20世纪的功能性图像设计》', 480, 'Neumann 所著（Functional Graphic Design in the 20s），魏玛图像设计专题研究中最具前沿性者。', [("Functional Graphic Design in the 20's", 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1141', '《图像设计在德国，18901945》', 480, 'Aynsley 所著（Graphic Design in Germany, 1890-1945），提供广阔视野。', [('Graphic Design in Germany, 1890-1945', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1142', '《进步的德国图像1900—1937》', 480, 'Cabarga 所著（Progressive German Graphics 1900-1937），德国广告图像视觉汇编。', [('Progressive German Graphics 1900-1937', 'en', '外文')], {'work_kind': '图'})
D('work', 'wrk-1143', '《德国现代：从威廉时期到魏玛时期的图像设计》', 480, 'Heller 与 Fili 合著（German Modern），德国广告图像视觉汇编。', [('German Modern: Graphic Design from Wilhelm to Weimar', 'en', '外文')], {'work_kind': '图'})
D('work', 'wrk-1144', '《路德维希·霍尔维恩》', 480, 'Frenzel 所著（Ludwig Hohlwein），展现霍尔韦恩为商业客户所作广告海报。', [('Ludwig Hohlwein', 'en', '外文')], {'work_kind': '图'})
D('work', 'wrk-1145', '《路德维希·霍尔维恩：1906—1940年的海报》', 480, 'Schneegass 编辑（Ludwig Hohlwein: Plakate der Jahre 1906-1940），海报档案。', [('Ludwig Hohlwein: Plakate der Jahre 1906-1940', 'en', '外文')], {'work_kind': '图'})
D('work', 'wrk-1146', '《先锋派页面设计，1900—1950》', 480, 'Andel 所著（Avant-Garde Page Design, 1900-1950），介绍先锋派版式设计。', [('Avant-Garde Page Design, 1900-1950', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1147', '《墨茨的流亡和超越：20世纪的先锋派杂志设计》', 480, '黑勒所著（Merz to Emigre and Beyond），介绍先锋派杂志设计。', [('Merz to Emigre and Beyond: Avant-Garde Magazine Design of the Twentieth Century', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1148', '《达达余象：反抗的辩证法》', 480, 'Foster 与 Kuenzli 等合著（Dada Spectrum），研究柏林达达。', [('Dada Spectrum: The Dialectics of Revolt', 'en', '外文')], {'work_kind': '文集'})
D('work', 'wrk-1149', '《乌托邦的奋斗：罗德琴科、李西茨基、莫霍利·纳吉，1917—1946》', 480, '马格林所著（The Struggle for Utopia），讨论德国构成主义及三位艺术家。', [('The Struggle for Utopia: Rodchenko, Lissitzky, Moholy-Nagy, 1917-1946', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1150', '《艺术是可以印刷的》', 480, 'Rattmeyer 等编辑的四册展览目录之一（Typographie kann unter Umständen Kunst sein），专研施维特斯平面设计。', [('Typographie kann unter Umständen Kunst sein', 'en', '外文')], {'work_kind': '图'})
D('work', 'wrk-1151', '《20 世纪的代表性设计师》', 482, 'Carter 所著（Twentieth Century Type Designers），介绍柯赫、特朗普与奇肖尔德。', [('Twentieth Century Type Designers', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1152', '《保罗·伦纳：版式的艺术》', 482, 'Burke 所著（Paul Renner: The Art of Typography）。', [('Paul Renner: The Art of Typography', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1153', '《鲁道夫·柯赫：文字、版式设计师，教师》', 482, 'Cinamon 所著（Rudolf Koch: Letterer, Type Designer, Teacher）。', [('Rudolf Koch: Letterer, Type Designer, Teacher', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1154', '《扬·奇肖尔德：版式设计师》', 482, 'McLean 所著（Jan Tschichold: Typographer）。', [('Jan Tschichold: Typographer', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1155', '《版式设计师扬·奇肖尔德的生活与工作》', 482, 'Klemke 编辑（Leben und Werk des Typographen Jan Tschichold）。', [('Leben und Werk des Typographen Jan Tschichold', 'en', '外文')], {'work_kind': '文集'})
D('work', 'wrk-1156', '《约翰·哈特菲尔德》', 482, 'Pachnicke 与 Honef 等编写（John Heartfield），记录其左翼政治设计工作。', [('John Heartfield', 'en', '外文')], {'work_kind': '图'})
D('work', 'wrk-1157', '《马利克出版社，1916—1947：柏林、布拉格、纽约》', 482, 'Fraser 编辑的马利克出版社展览小册页（Malik-Verlag, 1916-1947）。', [('Malik-Verlag, 1916-1947: Berlin, Prague, New York', 'en', '外文')], {'work_kind': '其他'})
D('work', 'wrk-1158', '《照片与社会》', 482, 'Freund 所著（Photography and Society），记载魏玛画报杂志与新闻摄影素材。', [('Photography and Society', 'en', '外文')], {'work_kind': '史书'})
D('work', 'wrk-1159', '《现代摄影报道：起源与演化，1910—1933》', 482, 'Gidal 所著（Modern Photojournalism: Origin and Evolution, 1910-1933）。', [('Modern Photojournalism: Origin and Evolution, 1910-1933', 'en', '外文')], {'work_kind': '史书'})

# ---------------- duplicates ----------------
DUP('place', '布拉格', 462, 'plc-0091', 'I 期已建卡')
DUP('institution', '德国共产党', 458, 'ins-0336', '本包前批以「共产党」为名建卡（KPD）')

with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('wrote', len(rows), '->', OUT)
