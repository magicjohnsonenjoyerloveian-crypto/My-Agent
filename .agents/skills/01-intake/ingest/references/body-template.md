# body-template

本文件是 unit 正文的抄写骨架，不是数据。

使用规则：
1. 复制对应类型的节，删掉所有注释行，只保留实际填写的字段。
2. 不使用的字段直接删除整行，不要留 null / [] / "" 占位
   （省略 = 尚未处理；null = 已核无载；[] = 已核明示无，三者不同）。
3. 注释中的 enum 值域即该字段允许的全部取值，不得增补。
4. 本文件不含示例数据，也不得添加示例数据。
5. civilization 类型未定义，本文件不提供其骨架（见 5.6）。
6. 本骨架填写后另存为 <unit_id>.yaml，存于 types.yaml 登记的目录下。

## 5.3 通用块

### 信封层（所有类型必填）

unit_id:            # 必填 · string · 前缀见 types.yaml（fam-/arv-/pol-/ach-/per-/ins-/plc-/wrk-/pub-/trm-/prc-/evt-）
label:              # 必填 · string · 主名，允许重名
label_alt:          # 可选 · array<{value: string, script: string, kind: enum}>；kind ∈ 别名|异写|外文|旧称|副题|原名
provenance:         # 必填 · array，至少 1 条；每条: citation(必填 string) / locator(可选 string) / quote(可选 string) / paraphrase(可选 string) / evidence_ref(可选 ref) / label_basis(可选 enum 仅「编者概括」，源文无专名时标，见契约 §2.2 changeset AJ)；quote 与 paraphrase 至少一项非空

### 追踪层（六项全可选；仅在通过核验后填，未核验则整块省略）

evidence_status:    # 可选 · enum · 原始|转录|二次|存疑|推测
confidence:         # 可选 · enum · 高|中|低
consensus:          # 可选 · enum · 定论|主流|分歧|孤证
last_verified:      # 可选 · date
review_due:         # 可选 · date
version:            # 可选 · int

## 5.4 十二类骨架

### family

unit_id:            # 必填 · fam-
label:              # 必填
label_alt:          # 可选 · 同 5.3
provenance:         # 必填 · 同 5.3
members:            # 可选 · array ← 成员；每条: person_ref(必填 ref→per-) / role(必填 enum 主支|旁支|配偶|附籍|仆从|客) / generation(可选 int|null) / lineage_status(必填 enum 在籍|出籍|绝嗣) / period(可选 {from,to}) / evidence_ref(必填 ref) / note(可选 ≤120)
alliances:          # 可选 · array ← 联姻；每条: counterpart_ref(必填 ref→fam-) / union_kind(必填 enum 初婚|再婚|纳妾|入赘|盟约) / person_refs(必填 ref[] 至少1) / direction(必填 enum 嫁出|娶入|对等) / period(可选 {from,to}) / terms_note(可选 text|null) / evidence_ref(必填 ref) / note(可选 ≤120)
custody:            # 可选 · array ← 保管；每条: object_ref(必填 ref→arv-/wrk- 或 unresolved:) / object_kind(必填 enum 谱牒|契书|器物|田产|牌位|其他) / custody_kind(必填 enum 自管|代管|寄管|失管) / holder_ref(必填 ref) / place_ref(可选 ref|null→plc-) / period(可选 {from,to}) / evidence_ref(必填 ref) / note(可选 ≤120)
records:            # 可选 · array ← 刊录；每条: entry_ref(必填 ref→arv-) / medium(必填 enum 谱|志|碑|契|册|其他) / issued_at(可选 {from,to}) / issuer_ref(可选 ref|null) / evidence_ref(必填 ref) / note(可选 ≤120)
related_unit_refs:  # 可选 · ref[]
summary:            # 可选 · text ≤300
derived_from:       # 可选 · map · 键为点路径，如 custody.place_ref

### archive

unit_id:            # 必填 · arv-
label:              # 必填
label_alt:          # 可选
provenance:         # 必填
custodian_ref:      # 必填 · ref
custody_kind:       # 必填 · enum 自管|代管|寄管|失管
holdings:           # 可选 · array ← 保管；每条: item_ref(必填 ref→arv-/wrk- 或 unresolved:) / item_kind(必填 enum 卷|册|单件|拓片|抄本) / period(可选 {from,to}) / condition(必填 enum 完整|残缺|佚存目录) / note(可选 ≤120)
entries:            # 可选 · array ← 刊录；每条: entry_ref(可选 ref→wrk-/arv-；未建 unit 时省略) / entry_title(必填 text) / medium(必填 enum 谱|志|碑|契|册|其他) / issued_at(可选 {from,to}) / issuer_ref(可选 ref|null) / evidence_ref(必填 ref) / note(可选 ≤120)
related_unit_refs:  # 可选 · ref[]
summary:            # 可选 · text ≤300
derived_from:       # 可选 · map

### polity

unit_id:            # 必填 · pol-
label:              # 必填
label_alt:          # 可选
provenance:         # 必填
authority_bearer_refs:      # 必填 · ref[] 至少 1
legitimation:               # 必填 · enum 世袭|受命|推举|征服|契约|混合
succession_rule:            # 可选 · enum|null 父死子继|兄终弟及|选举|指定|无定制
jurisdiction_territory_refs:# 可选 · ref[]
jurisdiction_note:          # 可选 · text ≤120
fiscal_basis:               # 可选 · enum[] 田赋|户税|商税|贡纳|役
seat_ref:                   # 可选 · ref|null → ach-
procedure:          # 可选 · array ← 内嵌规则要点，不建 unit；每条: kind(必填 enum 议事|任免|审议|征发|司法) / actor_refs(必填 ref[] 至少1) / note(必填 ≤120) / evidence_ref(必填 ref)
procedure_unit_refs:# 可选 · ref[] → prc-；规则已规范化时用，且须删除对应 procedure 内嵌条目
related_unit_refs:  # 可选 · ref[]
summary:            # 可选 · text ≤300
derived_from:       # 可选 · map

### architecture

unit_id:            # 必填 · ach-
label:              # 必填
label_alt:          # 可选
provenance:         # 必填
site_ref:           # 必填 · ref → plc-
footprint_area:     # 可选 · number|null · 平方米，不得为 0
storey_count:       # 可选 · int|null，不得为 0
function_primary:   # 必填 · enum 居住|祭祀|行政|仓储|防御|生产|交通
condition:          # 必填 · enum 存|残|毁|已改建|仅存基址
construction_phases:# 必填 · array 至少 1；每条: period(必填 {from,to}) / change_kind(必填 enum 始建|扩建|重修|改建|废毁) / sponsor_ref(可选 ref|null→pol-/ins-) / note(可选 ≤120) / evidence_ref(必填 ref)
function_history:   # 可选 · array；每条: period(必填 {from,to}) / function(必填 enum 同 function_primary) / evidence_ref(必填 ref) / note(可选 ≤120)
related_unit_refs:  # 可选 · ref[]
summary:            # 可选 · text ≤300
derived_from:       # 可选 · map

### person

unit_id:            # 必填 · per-
label:              # 必填
label_alt:          # 可选
provenance:         # 必填
birth_at:           # 可选 · {from,to}
death_at:           # 可选 · {from,to}
gender:             # 可选 · enum 男|女（不可判定则省略）
origin_place_ref:   # 可选 · ref|null → plc-
affiliations:       # 可选 · array；每条: org_ref(必填 ref→ins-/pol-) / role(必填 enum 任职|受学|隶属|寄居) / period(可选 {from,to}) / evidence_ref(必填 ref) / note(可选 ≤120)
related_unit_refs:  # 可选 · ref[]
summary:            # 可选 · text ≤300
derived_from:       # 可选 · map

### institution

unit_id:            # 必填 · ins-
label:              # 必填
label_alt:          # 可选
provenance:         # 必填
institution_kind:   # 必填 · enum 官署|书院|寺院|行会|军府|其他
founded_at:         # 可选 · {from,to}
dissolved_at:       # 可选 · {from,to}
seat_ref:           # 可选 · ref|null → plc-
parent_ref:         # 可选 · ref|null → ins-（自引用，单向）
offices:            # 可选 · array；每条: office_name(必填 text，不得用 title) / holder_refs(可选 ref[]→per-) / period(可选 {from,to}) / evidence_ref(必填 ref) / note(可选 ≤120)
related_unit_refs:  # 可选 · ref[]
summary:            # 可选 · text ≤300
derived_from:       # 可选 · map

### place

unit_id:            # 必填 · plc-
label:              # 必填
label_alt:          # 可选（历史地名、别称、旧称一律放此处）
provenance:         # 必填
place_kind:         # 必填 · enum 城|镇|村|山川|道路|区域|其他
existed_period:     # 可选 · {from,to} · 该地点被使用或存在的时期
admin_parent_ref:   # 可选 · ref|null → plc-（自引用，单向）
coord_lat:          # 可选 · number|null · 十进制度 WGS84
coord_lng:          # 可选 · number|null · 十进制度 WGS84；经纬须同时给或同时省略
related_unit_refs:  # 可选 · ref[]
summary:            # 可选 · text ≤300
derived_from:       # 可选 · map

### work

unit_id:            # 必填 · wrk-
label:              # 必填
label_alt:          # 可选
provenance:         # 必填
work_kind:          # 必填 · enum 史书|文集|方志|谱牒|碑铭|图|其他
creator_refs:       # 可选 · ref[] → per-（著者不明则省略，不写"佚名"）
composed_at:        # 可选 · {from,to}
related_unit_refs:  # 可选 · ref[]
summary:            # 可选 · text ≤300
derived_from:       # 可选 · map
# 本类型不设 publication_refs（反查由索引生成）

### publication

unit_id:            # 必填 · pub-
label:              # 必填
label_alt:          # 可选
provenance:         # 必填
work_ref:           # 必填 · ref → wrk-（不得用 unresolved:）
medium:             # 必填 · enum 刻本|抄本|活字|石印|影印|数字|其他
issued_at:          # 可选 · {from,to}
publisher_ref:      # 可选 · ref|null → ins-/per-
abstract:           # 可选 · text ≤500（本类型叙述出口，非 summary）
related_unit_refs:  # 可选 · ref[]
derived_from:       # 可选 · map

### term

unit_id:            # 必填 · trm-
label:              # 必填
label_alt:          # 可选
provenance:         # 必填
definition:         # 必填 · text ≤300（本类型叙述出口；不得写"见某书"代替）
term_kind:          # 必填 · enum 官名|地名|制度名|器物名|概念|其他
parent_term_ref:    # 可选 · ref|null → trm-（自引用，单向）
related_unit_refs:  # 可选 · ref[]
derived_from:       # 可选 · map

### procedure

unit_id:            # 必填 · prc-
label:              # 必填
label_alt:          # 可选
provenance:         # 必填
procedure_kind:     # 必填 · enum 礼仪|科举|司法|赋役|军事|其他
performer_refs:     # 可选 · ref[] → ins-/pol-/per-
period:             # 可选 · {from,to}
steps:              # 可选 · array；每条: seq(必填 int，从1起连续不跳号) / action(必填 text ≤120) / actor_refs(可选 ref[]) / evidence_ref(必填 ref) / note(可选 ≤120)
related_unit_refs:  # 可选 · ref[]
summary:            # 可选 · text ≤300
derived_from:       # 可选 · map
# 本类型不记录单次举行的日期与参与者（那是 event）

### event

unit_id:            # 必填 · evt-
label:              # 必填
label_alt:          # 可选
provenance:         # 必填
event_kind:         # 必填 · enum 战争|灾异|政变|营建|迁徙|制度变更|其他
occurred_at:        # 必填 · {from,to}（from 与 to 不得同时为 null）
place_ref:          # 可选 · ref|null → plc-
cause_refs:         # 可选 · ref[]
outcome_refs:       # 可选 · ref[]
participants:       # 可选 · array；每条: actor_ref(必填 ref→per-/ins-/pol-) / role(必填 enum 主使|参与|受害|旁观) / evidence_ref(可选 ref；证据以卡级 provenance 为准) / note(可选 ≤120)
related_unit_refs:  # 可选 · ref[]
summary:            # 可选 · text ≤300
derived_from:       # 可选 · map

## 5.5 填写顺序

1. unit_id        按 types.yaml 前缀 + 全局递增序号，作废号不回收
2. label / label_alt
3. provenance     先做：后续每个字段的 evidence_ref 都要指向它
4. 类型层必填字段
5. 容器条目（每条必须有 evidence_ref）
6. related_unit_refs
7. derived_from   若有取自 institution / place 材料的字段
8. summary / abstract / definition  最后写：承接前面无法结构化的事实
9. 追踪层         仅在通过核验后填，未核验则整块省略

## 5.6 civilization 未定义说明

civilization: 未定义

本类型当前 fields: undefined，契约仅允许信封字段 unit_id / label / label_alt / provenance。
不提供骨架，不得据此创建 civ- 前缀 unit。
定义前提（三者齐备才动）：对象边界声明、至少 2 个实例、与其余 12 类的包含/并列/正交关系。
