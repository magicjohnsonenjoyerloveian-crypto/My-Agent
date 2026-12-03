# full1 / full3 候选检索与四方字段比对

日期：2026-12-03

> `full13.md` 不存在；实际来源只有 `02-sources/full1/full1.md` 与 `02-sources/full3/full3.md`。按禁令 1 不推定二者等同，以下检索只覆盖这两个文件。
> `civilization` 按令不检索、不建卡。

## 一、候选检索

| 类别 | 检索词 | 命中行号 | 原文片段（≤20 字） | 判定 |
|---|---|---|---|---|
| work | `《》 书名 著 出版 一书 版次 印` | full1 15、103、105–114；full3 8、136、138、144、146、176 | `《世界历史：新观点》`；`The Visual Arts: A History`；`《力学纲要》`；`《气体力学》` | 仅提及入池：书目 / 引用，未对著作本身作内容陈述 |
| publication | 同上 | full1 103、106–114；full3 136、138、144 | `World History: A New Perspective`；`The Visual Arts: A History, 4th ed.`；`《气体力学》` | 仅提及入池：缺 `work_ref` 与 `medium` |
| polity | `王朝 帝国 王国 政权 统治 君主 朝` | full3 14、16、20、74、90、94、104、116、122、124、132、134；full1 91（“朝拜”误命中） | `罗马帝国`；`拜占庭帝国`；`萨珊王朝` | 仅提及入池：缺 `authority_bearer_refs` / `legitimation` |
| architecture | `建筑 遗址 房屋 墓葬 工场 遗迹 聚落 城址` | full1 70、75；full3 10、12、14、136 | `帕特农神庙`；`道路、桥梁、沟渠`；`斧头工场`；`基督教建筑` | 仅提及入池：缺 `site_ref` / `construction_phases` / 证据 |
| institution | `博物馆 学会 大学 机构 委员会 研究所` | full1 65；full3 16、107 | `丹麦国家博物馆`；`圣十字博物馆`；`政府机构` | 仅提及入池：地点 / 图注提及，无机构陈述 |
| archive | `档案 藏品 手稿 图录 编号 库房` | full3 66 | `莎草纸手稿` | 无：泛称，无具名档案对象 |
| procedure | `工艺 流程 技术 打制 制作 工序 技法` | full1 43、59、63、77、83；full3 34、74、80、84、136 | `打制`；`Mode 3`；`铸造`；`烧制` | 仅提及入池：技术描述，无命名 procedure 对象 |
| family | `家族 世系 族谱 亲属 世系表` | full3 10 | `家族中的长辈` | 无：泛称，无具名家族 |
| civilization | 不检索 | — | — | `undefined`；不检索、不建卡 |

结论：**可独立建卡 0 类**。现有卡覆盖 `person` / `place` / `term` / `event` 4 类；其余 9 类无新建卡。

## 二、四方字段静态比对

说明：

- 集合按字段名去重；容器名单列。
- `模板 / 契约 / 清单` 三列已由 V1 与 2.3 自动校验；本次实算三源完全一致。
- 校验器没有全量字段白名单，只有 `TYPE_REQUIRED` / `CONTAINERS` 的**必填子集**。因此「清单有、校验器无」对可选字段是正常设计，不是漏检；只有必填字段缺失才是漏检。

| 类型 | 模板 = 契约 = 清单字段 | 校验器必填 | 差异方向 |
|---|---|---|---|
| family | `alliances, counterpart_ref, custody, custody_kind, derived_from, direction, entry_ref, evidence_ref, generation, holder_ref, issued_at, issuer_ref, lineage_status, medium, members, note, object_kind, object_ref, period, person_ref, person_refs, place_ref, records, related_unit_refs, role, summary, terms_note, union_kind` | 无顶层必填；members / alliances / custody / records 为可选容器，条目字段条件必填 | 三源一致；无校验器多要求；可选字段不在必填子集，非漏检 |
| archive | `condition, custodian_ref, custody_kind, derived_from, entries, entry_ref, entry_title, evidence_ref, holdings, issued_at, issuer_ref, item_kind, item_ref, medium, note, period, related_unit_refs, summary` | `custodian_ref`、`custody_kind`；holdings / entries 条目字段条件必填 | 三源一致；无漏登记；无可选字段误判为必填 |
| polity | `actor_refs, authority_bearer_refs, derived_from, evidence_ref, fiscal_basis, jurisdiction_note, jurisdiction_territory_refs, kind, legitimation, note, procedure, procedure_unit_refs, related_unit_refs, seat_ref, succession_rule, summary` | `authority_bearer_refs`、`legitimation`；procedure 条目字段条件必填 | 三源一致；无必填漏检 |
| architecture | `change_kind, condition, construction_phases, derived_from, evidence_ref, footprint_area, function, function_history, function_primary, note, period, related_unit_refs, site_ref, sponsor_ref, storey_count, summary` | `site_ref`、`function_primary`、`condition`、`construction_phases`；phases 字段条件必填 | 三源一致；`construction_phases` 必填容器在三源与校验器均存在 |
| person | `affiliations, birth_at, death_at, derived_from, evidence_ref, gender, note, org_ref, origin_place_ref, period, related_unit_refs, role, summary` | 无顶层必填；affiliations 条目字段条件必填 | 三源一致；无必填漏检 |
| institution | `derived_from, dissolved_at, evidence_ref, founded_at, holder_refs, institution_kind, note, office_name, offices, parent_ref, period, related_unit_refs, seat_ref, summary` | `institution_kind`；offices 条目字段条件必填 | 三源一致；无必填漏检 |
| place | `admin_parent_ref, coord_lat, coord_lng, derived_from, existed_period, place_kind, related_unit_refs, summary` | `place_kind` | 三源一致；`existed_period` 为可选字段，不在必填子集，非漏检 |
| work | `composed_at, creator_refs, derived_from, related_unit_refs, summary, work_kind` | `work_kind` | 三源一致；无必填漏检 |
| publication | `abstract, derived_from, issued_at, medium, publisher_ref, related_unit_refs, work_ref` | `work_ref`、`medium` | 三源一致；无必填漏检 |
| term | `definition, derived_from, parent_term_ref, related_unit_refs, term_kind` | `definition`、`term_kind` | 三源一致；无必填漏检 |
| procedure | `action, actor_refs, derived_from, evidence_ref, note, performer_refs, period, procedure_kind, related_unit_refs, seq, steps, summary` | `procedure_kind`；steps 条目字段条件必填 | 三源一致；无必填漏检 |
| event | `actor_ref, cause_refs, derived_from, event_kind, evidence_ref, note, occurred_at, outcome_refs, participants, place_ref, related_unit_refs, role, summary` | `event_kind`、`occurred_at`；participants 条目字段条件必填 | 三源一致；`participants.evidence_ref` 可选，不在必填子集，非漏检 |
| civilization | `<无>` | `<无>` | 类型层 undefined；仅信封层 |

### 差异结论

- 「骨架有、契约无」：0。
- 「契约有、清单无」：0。
- 「清单有、校验器无」：仅可选字段；无必填字段漏检。
- 「校验器有、骨架无」：0。
- 结论：**没有必填字段的四方漂移**；校验器不是全量字段白名单，不能把可选字段不在必填子集误报为漏检。
