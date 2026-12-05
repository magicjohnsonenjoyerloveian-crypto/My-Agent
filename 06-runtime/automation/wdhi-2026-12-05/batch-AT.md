# Batch AT — institution 第四批（100 项：写明 99、deferred 1）

- 日期：2026-12-05
- 输入：`worksheet-AT.jsonl`（100 项 institution / km=novel）
- 提案：`pipeline/propose_labels.py` → `review-AT.tsv`（AUTO 46 / LATIN 19 / LCS 9 / NA 12 / NONE 14）
- 审阅：Agent 逐条核源文后写 `overrides-AT.json`（99 项）→ `adj_entity_data.py` → `decisions-AT.jsonl`
- 备份：`backup-AT-pre.tar.gz`

## 结果

| 指标 | 值 |
| --- | --- |
| 写回 | **99 / 100**（deferred 1） |
| 分配 ID | `ins-0151 … ins-0249` |
| guard | 99/99 ALLOW |
| body gate | FAIL lines = 0 |
| processing gate | RESULT: PASS (ok=18, warn=0) |
| graph | 卡 2877 张、边 7 条、孤立 2863 |
| 账本 | total 4834 / applied **2840** / pending **1805** / blocked 36 / deferred **110** / dup 43 |

## 本批的审阅重点

提案命中率显著高于上一批（AUTO+LATIN 65/100），但**自动提案仍不能直接落卡**，逐条改动集中在四类：

1. **LATIN 级取错中文段**（仍是最主要错源）：`倍耐力` 提案成「功企业中有倍特力公司」→ 源文实作 `倍特力公司`；`科斯塔` 提案成「瑞典玻璃公司科斯塔」中的整段；`李塔拉`/`欧瑞诗` 提案带上「芬兰公司」「瑞典公司」定语；`二十人` 提案成「也被称作」。一律回退到**源文括注前的中文专名**本身。
2. **LCS 只命中泛词**：`四只猫咖啡馆` 提案成「咖啡馆」（配到 full11 的维也纳咖啡馆椅子）、`蒂法尼工作室` 提案成「工作室」、`新艺术商店` 提案成「新艺术」。改按具体行定位：full12:504 `四只猫`、full12:516 `蒂芙尼工作室`、full12:117 `L'Art Nouveau`。
3. **候选是编者概括、源文另有写法**（本批最集中的一类）：`伍顿办公桌公司`→`印第安纳波利斯伍顿桌椅公司`；`S. S. White牙科制造公司`→`S.S.怀特牙科设备生产制造公司`；`A. H. Andrews & Co.`/`L. Prang & Company`/`G. T. Brown & Co.`→`A. H. Andrews & Co.`/`L. 普朗公司`/`G.T.布朗公司`；`Copeland & Day`/`Stone & Kimball`/`Way & Williams`→`科普蓝和戴公司`/`斯通和金博尔公司`/`韦和威廉姆斯公司`；`Village Press`→`魏乐志印刷所`；`E. Remington & Sons`→`E. 雷明顿父子公司`；`A. McKim & Company`→`A. 麦基姆公司`；`William Notman & Son`→`威廉·诺特曼父子公司`；`Kosmic Co.`→`考斯梅克有限公司`；`James Marshall & Company`→`詹姆斯·马歇尔公司`；`Pratt & Whitney`→`普拉特惠特尼有限公司`；`Ott and Brewer`→`奥特和布鲁尔公司`；`Niedecken-Walbridge`→`聂德肯-沃尔布里奇公司`；`Debschitz School`→`德布茨学校`；`Binnenhuis`→`宾恩会斯`；`Forges St.-Maurice`→`福尔日·圣-莫里斯`；`Gödöllő`→`艺术家聚居地`（源文未给该聚落专名，只有「葛德乐市的艺术家聚居地」）。
4. **标点/空格必须照抄源文**：`宾 - 格兰达公司`（前后带空格）、`蒙哥马利-沃德公司`（连字符，候选用了间隔号）、`S.S.怀特`（无空格）、`古斯塔夫斯贝尔`（非「贝里」）、`瑞米瑞玻璃厂`（非「赖耶米拉」）、`哈格夫斯制椅厂`（非「哈加福斯」）、`罗斯兰厂`（非「罗斯特兰」）、`蒂芙尼工作室`（非「蒂法尼」）。

## deferred 1 项

`cand-wdhi-3338 罗伊克罗夫特（Roycroft）`：源文（full13:229/307/309）只写哈伯德在**东奥罗拉**建立「手工艺者和学徒的工作社群」，雇员被称「皇家佃农」，全库未出现 Roycroft 之名。按 source_backed_only 不外部补名，转 deferred 待裁决。

## 队列余量

institution 余 **160**；work 198、person 126、publication 113、place 99、architecture 76、event 61、term 58、polity 47、archive 21、family 9、procedure 5。unit 待写回合计 **973**，另 claim 391、evidence 428、relation 13 未动。三道门禁全 PASS，未 commit。
