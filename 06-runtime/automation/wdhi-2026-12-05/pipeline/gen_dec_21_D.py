#!/usr/bin/env python3
"""生成 第21章 301-450 行 人物/机构 裁决 JSONL。"""
import json, pathlib

OUT = pathlib.Path(__file__).with_name('decisions-21-D.jsonl')
SRC = '02-sources/2026-margolin-world-design-history-ii/第21章魏玛德国/full21.md'
rows = []
seq = [0]


def D(utype, uid, label, line, text, alt=None, fields=None, state='applied', km=None):
    seq[0] += 1
    d = {
        'candidate_id': f'cand-wdhi2-21-D-{seq[0]:03d}',
        'unit_type': utype, 'unit_id': uid, 'label': label,
        'label_alt': [{'value': v, 'script': s, 'kind': k} for v, s, k in (alt or [])],
        'source_file': SRC, 'line': line, 'quote': '', 'summary': text,
        'card_fields': fields or {},
        'decision': {'status': 'approved', 'reason': '源文述及该实体，语义判为' + utype,
                     'decided_by': 'Agent', 'decided_at': '2026-12-07'},
        'state_target': state,
    }
    if km:
        d['knowledge_match'] = km
    rows.append(d)


def DUP(utype, label, line, target):
    D(utype, target, label, line, f'库内已有同实体卡 {target}，本处为再次提及，不重复建卡。',
      state='duplicate_skipped', km={'status': 'existing_target', 'target_refs': [target], 'notes': 'I 期已建卡'})


# ---- person ----
D('person', 'per-1275', '玛格丽特·许特·利霍茨基', 306, '奥地利出身的女建筑师；设计法兰克福厨房，以效率与船上厨房形式为基础。', [('Grete Schütte-Lihotzky', 'en', '外文')])
D('person', 'per-1276', '凯瑟琳·比彻', 306, '美国人；其家居效率观念激发许特·利霍茨基设计法兰克福厨房。', [('Catherine Beecher', 'en', '外文')])
D('person', 'per-1277', '沃尔特·德雷赛尔', 310, '图像设计师、画廊负责人；任新法兰克福设计顾问，主管城市广告与灯光广告位置。', [('Walter Dexel', 'en', '外文')])
D('person', 'per-1278', '卡尔·彼得·罗尔', 310, '艺术家，曾为包豪斯学生；为医疗行业设计标准化公共识别系统。', [('Karl Peter Rohl', 'en', '外文')])
D('person', 'per-1279', '罗伯特·米歇尔', 310, '艺术家；为大型户外广告牌绘制构成主义画面。', [('Robert Michel', 'en', '外文')])
D('person', 'per-1280', '汉斯·莱斯蒂科', 310, '法兰克福城市图像设计师；监管从海报到书籍封面的设计。', [('Hans Leistikow', 'en', '外文')])
D('person', 'per-1281', '恩斯特·梅', 310, '建筑师，新法兰克福规划主持者；1925至1930年率队赴苏联参与新工业城市规划。', [('Ernst May', 'en', '外文')])
D('person', 'per-1282', '勒·柯布西耶', 315, '法国建筑师，现代主义代表；参与魏森霍夫国际建筑展住宅设计。', [('Le Corbusier', 'en', '外文')])
D('person', 'per-1283', '汉斯·夏隆', 315, '德国建筑师；参与魏森霍夫国际建筑展住宅设计。', [('Hans Scharoun', 'en', '外文')])
D('person', 'per-1284', '维克托·布儒瓦', 315, '建筑师；参与魏森霍夫国际建筑展住宅设计。', [('Victor Bourgeois', 'en', '外文')])
D('person', 'per-1285', '马特·斯坦', 315, '荷兰建筑师；第一把悬臂椅设计者，为低收入者设计联排住宅。', [('Mart Stam', 'en', '外文')])
D('person', 'per-1286', 'J. J.P. 乌德琴', 315, '荷兰建筑师；为低收入群体设计魏森霍夫联排住宅。', [('J.J.P. Oud', 'en', '外文')])
D('person', 'per-1287', '阿道夫·施内克', 317, '斯图加特工艺美术学校设计师；为廉价家具设计批量化生产流水线。', [('Adolf Schneck', 'en', '外文')])
D('person', 'per-1288', '安德烈·吕尔萨', 336, '法国设计师；其钢管椅设计由托尼特公司生产。', [('Andre Lurcat', 'en', '外文')])
D('person', 'per-1289', '贝威', 338, '源文称很可能是托尼特虚拟出来的法国建筑师，为其钢管椅署名。', [('Bewe', 'en', '外文')])
D('person', 'per-1290', '瓦伦汀·兹特拉', 360, '慕尼黑商业艺术家。', [('Valentin Zietara', 'en', '外文')])
D('person', 'per-1291', '奥托·欧特勒', 360, '慕尼黑商业艺术家；有时模仿霍尔韦恩对上层社会男女的描绘。', [('Otto Ottler', 'en', '外文')])
D('person', 'per-1292', 'J. V. 恩格尔哈德', 360, '慕尼黑海报艺术家。', [('J. V. Engehard', 'en', '外文')])
D('person', 'per-1293', '沃尔特·施纳肯伯格', 360, '艺术家、插画师；参考19世纪90年代法国酒吧海报创造插画风格。', [('Walter Schnackenberg', 'en', '外文')])
D('person', 'per-1294', '弗里茨·罗森', 365, '柏林商业艺术家；1922年接手伯恩哈特的工作室。', [('Fritz Rosen', 'en', '外文')])
D('person', 'per-1295', '鲁西安·伯恩哈特', 365, '柏林海报设计师；1922年赴纽约，仍与罗森合作。', [('Lucian Bernhard', 'en', '外文')])
D('person', 'per-1296', '尤里乌斯·克林格', 365, '维也纳海报艺术家；以幽默扭曲图像为特征。', [('Julius Klinger', 'en', '外文')])
D('person', 'per-1297', '威利·维尔伯', 365, '海报艺术家；常绘建筑结构并以巨大三维字母书写产品名。', [('Willy Willrab', 'en', '外文')])
D('person', 'per-1298', '奥托·阿尔佩克', 365, '海报艺术家；委托方包括北德意志劳埃德船运公司。', [('Otto Arpke', 'en', '外文')])
D('person', 'per-1299', '贾博·维尔兹', 365, '海报艺术家；绘画风格近法国时尚插画的拉长人物形象。', [('Jupp Wiertz', 'en', '外文')])
D('person', 'per-1300', '马克斯·比特福', 365, '海报艺术家；风格受立体主义影响，常具抽象趋势。', [('Max Bittrof', 'en', '外文')])
D('person', 'per-1301', '朵拉·蒙克梅耶·科蒂', 367, '德累斯顿海报艺术家，兼设计大量商标；作品常含狡猾机智。', [('Dora Mönkmeyer Corty', 'en', '外文')])
D('person', 'per-1302', '弗里茨·海尔默特·埃姆克', 369, '版式与书籍设计师、制造联盟成员；为1914年科隆制造联盟展设计海报。', [('Fritz Hellmut Ehmcke', 'en', '外文')])
D('person', 'per-1303', '杰里米·安斯利', 369, '历史学家；称埃姆克为「现代保守主义者」。', [('Jeremy Aynsley', 'en', '外文')])
D('person', 'per-1304', '卡尔·施匹克', 371, '以商标设计著称的商业艺术家，兼绘小型连环画。', [('Karl Schulpig', 'en', '外文')])
D('person', 'per-1305', '威廉·德夫克', 371, '商标设计师；设计多结合字母或创建抽象形式。', [('Wilhelm Defke', 'en', '外文')])
D('person', 'per-1306', 'H. K. 弗伦策尔', 375, '德国商业艺术家，《国际广告艺术》杂志编辑。', [('H. K. Frenzel', 'en', '外文')])
D('person', 'per-1307', '雅各布·艾尔巴尔', 384, '字体设计师；1926年设计几何体（Erbar）无衬线字体。', [('Jacob Erbar', 'en', '外文')])
D('person', 'per-1308', '保罗·伦纳', 386, '字体设计师、制造联盟早期支持者；设计未来体（Futura），主持德国图书印刷大师学校。', [('Paul Renner', 'en', '外文')])
D('person', 'per-1309', '鲁道夫·柯赫', 390, '金世博铸字厂造型设计师；设计卡贝尔、齐柏林、诺伊兰等字体。', [('Rudolf Koch', 'en', '外文')])
D('person', 'per-1310', '海因里希·约斯特', 395, '鲍尔铸字厂印刷主管；设计加粗新埃及字母表。', [('Heinrich Jost', 'en', '外文')])
D('person', 'per-1311', '乔治·特朗普', 395, '字体设计师，施耐德勒学生；设计德国人、阴影、符号等字体。', [('Georg Trump', 'en', '外文')])
D('person', 'per-1312', 'F.H.恩斯特·施耐德勒', 397, '斯图加特艺术学院字体设计教师；倡「斯图加特学校」版式。', [('F. H. Ernst Schneidler', 'en', '外文')])
D('person', 'per-1313', '伊姆雷·赖纳', 397, '版式与字体设计师，施耐德勒学生；设计柯文纳斯字体。', [('Imre Reiner', 'en', '外文')])
D('person', 'per-1314', '沃尔特·布鲁迪', 397, '版式设计师，施耐德勒学生。', [('Walter Brudi', 'en', '外文')])
D('person', 'per-1315', '马克斯·布肖茨', 401, '画家、图像设计师；与肯尼斯创办广告构造工作室，后任教福克旺学校。', [('Max Burchartz', 'en', '外文')])
D('person', 'per-1316', '约翰内斯·肯尼斯', 411, '图像设计师；与布肖茨创办德国第一个现代图像设计工作室广告构造。', [('Johannes Canis', 'en', '外文')])
D('person', 'per-1317', '约翰内斯·墨赞', 411, '新版式拥护者之一。', [('Johannes Molzahn', 'en', '外文')])
D('person', 'per-1318', '威利·鲍迈斯特', 411, '新版式拥护者之一。', [('Willi Baumeister', 'en', '外文')])
D('person', 'per-1319', '凯萨·多梅拉', 411, '新版式拥护者之一。', [('Cesar Domela', 'en', '外文')])
D('person', 'per-1320', '安东·斯坦科夫斯基', 413, '布肖茨的学生；1929年移居瑞士，成为瑞士构成派平面设计创始人。', [('Anton Stankowski', 'en', '外文')])
D('person', 'per-1321', '库尔特·科尔夫', 428, '《柏林画报》编辑；较早感知图片报道潜力并培养摄影记者。', [('Kurt Korff', 'en', '外文')])
D('person', 'per-1322', '艾瑞克·萨洛蒙', 430, '摄影记者，为科尔夫及各家杂志工作。', [('Erich Salomon', 'en', '外文')])
D('person', 'per-1323', '蒂姆', 430, '摄影记者。', [('Tim Gidal', 'en', '外文')])
D('person', 'per-1324', '乔格·锡达尔', 430, '摄影记者。', [('George Gidal', 'en', '外文')])
D('person', 'per-1325', '菲利克斯·曼', 430, '摄影记者。', [('Felix Man', 'en', '外文')])
D('person', 'per-1326', '沃尔夫冈·韦伯', 430, '摄影记者。', [('Wolfgang Weber', 'en', '外文')])
D('person', 'per-1327', '奥斯卡·巴纳克', 430, '1913年发明轻便型莱卡相机，使摄影记者摆脱笨重平板相机。', [('Oskar Barnack', 'en', '外文')])
D('person', 'per-1328', '斯蒂凡·洛伦特', 432, '《慕尼黑画报》驻柏林办公室主编，科尔夫主要竞争对手；擅照片叙事编排。', [('Stefan Lorant', 'en', '外文')])
D('person', 'per-1329', '厄普顿·辛克莱', 440, '美国左翼作家；马利克出版社出版其四部小说，含《油》。', [('Upton Sinclair', 'en', '外文')])
D('person', 'per-1330', '库尔特·图霍夫斯基', 442, '作家；盛赞哈特菲尔德为马利克出版社所作蒙太奇封面。', [('Kurt Tucholsky', 'en', '外文')])
D('person', 'per-1331', '布朗诺·德雷斯勒', 444, '德国图书印刷协会成员，与社会民主党关系紧密。', [('Bruno Dressler', 'en', '外文')])
D('person', 'per-1332', '沃尔特·蒂曼', 401, '版式与书籍装帧设计师，莱比锡国家图形艺术学院校长。', [('Walter Tiemann', 'en', '外文')])

# ---- institution ----
D('institution', 'ins-0371', '斯图加特工艺美术学校', 317, '施内克任教的设计学校，参与廉价家具设计。', [], {'institution_kind': '其他'})
D('institution', 'ins-0372', '巴伐利亚家居生活', 317, '德国南部的家居机构，施内克为其设计批量家具流水线。', [('Bayerische Hausrathilfe', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0373', '海勒劳德国艺术与手工工坊', 319, '始自新艺术时期的手工工坊，1927年采用机器生产，成为标准化家具生产领军者。', [('German Workshops for Arts and Crafts', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0374', '托尼特', 336, '奥地利家具公司；首家向大众市场介绍钢管家具，生产布劳耶、米斯等设计。', [('Tonet', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0375', '德国广告艺术协会', 352, '1919年成立的商业艺术家组织。', [('Bund der Deutschen Gebrauchsgraphiker', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0376', '北德意志劳埃德船运公司', 365, '德国船运公司；阿尔佩克的委托方之一。', [('Norddeutscher Lloyd', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0377', '豪斯诺伊尔堡', 373, '香烟生产商；哈丹克的长期合作厂商。', [('Haus Neuerburg', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0378', '卡洛德玛', 373, '冷霜生产商；哈丹克的长期合作厂商。', [('Kaloderma', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0379', '鲍尔铸字厂', 390, '德国铸字厂；1927年采用未来体，并出品黑人等字体。', [('Bauer', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0380', '金世博铸字厂', 390, '德国铸字厂；委托柯赫设计卡贝尔等字体。', [('Gebr. Klingspor', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0381', '蒙纳公司', 395, '英国铸字公司；以「奥赛罗」命名其黑体字。', [('Monotype', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0382', '国家图形艺术学院', 401, '莱比锡的图形艺术院校（State Academy for the Graphic Arts），奇肖尔德在此学习书法与版式。', [('State Academy for the Graphic Arts', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0383', '德国图书印刷大师学校', 388, '1927年开办，伦纳主持，奇肖尔德在此任教。', [('Master School for German Book Printers', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0384', '图形艺术职业学校', 388, '慕尼黑为印刷商业服务的学校（Graphische Berufsschule），伦纳任校长。', [('Graphische Berufsschule', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0385', '福克旺工艺美术学校', 413, '艾森的设计学校（Folkwangschule）；1927年布肖茨在此讲授图像设计与广告。', [('Folkwangschule', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0386', '波鸿矿业和铸铁制造协会', 413, '鲁尔区重工业企业，广告构造的主要委托方。', [('Bochum Association for Mining and Cast Iron Manufacture', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0387', '广告构造', 413, '1924年布肖茨与肯尼斯创办的德国第一个现代图像设计工作室（WERBEBAU），位于波鸿。', [('WERBEBAU', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0388', '新广告设计师环', 418, '1928年施维特斯创立的设计师团体，推崇新版式，出版《注视》。', [('circle of new advertising designers', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0389', '慕尼黑画报社', 424, '1923年成立的画报出版社（Münchner Illustrierte Presse），《柏林画报》主要竞争对手。', [('Münchner Illustrierte Presse', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0390', '乌尔斯坦因出版公司', 426, '柏林出版公司；《柏林画报》所属，另出《友好》《女士》等刊。', [('Ullstein', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0391', '古腾堡读书俱乐部', 444, '1924年成立，为大众提供廉价书籍。', [('Büchergilde Gutenberg', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0392', '图书行会', 444, '1924年成立，奇肖尔德为其设计系列封面。', [('Bücherkreis', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0393', '德国图书印刷协会', 444, '德雷斯勒所属的印刷业组织（Bildungsverband der Deutschen Buchdrucker）。', [('Bildungsverband der Deutschen Buchdrucker', 'en', '外文')], {'institution_kind': '其他'})
D('institution', 'ins-0394', '法兰克福工艺美术学校', 386, '伦纳与罗尔曾在此任教的设计学校。', [], {'institution_kind': '其他'})
D('institution', 'ins-0395', '鲁普雷希特法新社', 369, '埃姆克自1913至1934年任职的新闻机构。', [], {'institution_kind': '其他'})

# ---- duplicates ----
DUP('person', '克里斯汀·弗雷德里克', 306, 'per-1034')
DUP('person', '爱德华·约翰斯顿', 384, 'per-0600')
DUP('person', '安娜·西蒙斯', 384, 'per-0604')
DUP('person', '米斯·凡·德·罗', 315, 'per-1264')
DUP('person', '马塞尔·布劳耶', 317, 'per-1237')

with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('wrote', len(rows), '->', OUT)
