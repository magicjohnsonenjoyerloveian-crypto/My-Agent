# 第三步字段使用清单

| 字段全路径 | 出自契约哪一节 | 用在哪一步 |
|---|---|---|
| `unit_id` | §二 | 建卡/补卡；归属准入 |
| `label` | §二 | 发现对象；准入四问；建卡/补卡 |
| `label_alt` | §二 | 发现对象；建卡/补卡 |
| `label_alt.value` | §二 | 发现对象；建卡/补卡 |
| `label_alt.script` | §二 | 发现对象；建卡/补卡 |
| `label_alt.kind` | §二 | 发现对象；建卡/补卡 |
| `provenance` | §二 | 逐段读；准入四问；记 provenance |
| `provenance.citation` | §三 | 逐段读；准入四问；记 provenance |
| `provenance.locator` | §三 | 逐段读；记 provenance |
| `provenance.quote` | §三 | 逐段读；记 provenance |
| `provenance.paraphrase` | §三 | 逐段读；记 provenance |
| `provenance.evidence_ref` | §三 | 逐段读；记 provenance |
| `evidence_status` | §五 | 验证（本步不定义） |
| `confidence` | §五 | 验证（本步不定义） |
| `consensus` | §五 | 验证（本步不定义） |
| `last_verified` | §五 | 验证（本步不定义） |
| `review_due` | §五 | 验证（本步不定义） |
| `version` | §五 | 验证（本步不定义） |
| `family.related_unit_refs` | §6.1 | 建卡/补卡 |
| `family.summary` | §6.1 | 建卡/补卡 |
| `family.derived_from` | §6.1 | 建卡/补卡 |
| `family.members` | §6.1 members[] | 建卡/补卡 |
| `family.members.person_ref` | §6.1 members[] | 准入四问；建卡/补卡 |
| `family.members.role` | §6.1 members[] | 准入四问；建卡/补卡 |
| `family.members.generation` | §6.1 members[] | 建卡/补卡 |
| `family.members.lineage_status` | §6.1 members[] | 准入四问；建卡/补卡 |
| `family.members.period` | §6.1 members[] | 建卡/补卡 |
| `family.members.evidence_ref` | §6.1 members[] | 准入四问；建卡/补卡 |
| `family.members.note` | §6.1 members[] | 建卡/补卡 |
| `family.alliances` | §6.1 alliances[] | 建卡/补卡 |
| `family.alliances.counterpart_ref` | §6.1 alliances[] | 准入四问；建卡/补卡 |
| `family.alliances.union_kind` | §6.1 alliances[] | 准入四问；建卡/补卡 |
| `family.alliances.person_refs` | §6.1 alliances[] | 准入四问；建卡/补卡 |
| `family.alliances.direction` | §6.1 alliances[] | 准入四问；建卡/补卡 |
| `family.alliances.period` | §6.1 alliances[] | 建卡/补卡 |
| `family.alliances.terms_note` | §6.1 alliances[] | 建卡/补卡 |
| `family.alliances.evidence_ref` | §6.1 alliances[] | 准入四问；建卡/补卡 |
| `family.alliances.note` | §6.1 alliances[] | 建卡/补卡 |
| `family.custody` | §6.1 custody[] | 建卡/补卡 |
| `family.custody.object_ref` | §6.1 custody[] | 准入四问；建卡/补卡 |
| `family.custody.object_kind` | §6.1 custody[] | 准入四问；建卡/补卡 |
| `family.custody.custody_kind` | §6.1 custody[] | 准入四问；建卡/补卡 |
| `family.custody.holder_ref` | §6.1 custody[] | 准入四问；建卡/补卡 |
| `family.custody.place_ref` | §6.1 custody[] | 建卡/补卡 |
| `family.custody.period` | §6.1 custody[] | 建卡/补卡 |
| `family.custody.evidence_ref` | §6.1 custody[] | 准入四问；建卡/补卡 |
| `family.custody.note` | §6.1 custody[] | 建卡/补卡 |
| `family.records` | §6.1 records[] | 建卡/补卡 |
| `family.records.entry_ref` | §6.1 records[] | 准入四问；建卡/补卡 |
| `family.records.medium` | §6.1 records[] | 准入四问；建卡/补卡 |
| `family.records.issued_at` | §6.1 records[] | 建卡/补卡 |
| `family.records.issuer_ref` | §6.1 records[] | 建卡/补卡 |
| `family.records.evidence_ref` | §6.1 records[] | 准入四问；建卡/补卡 |
| `family.records.note` | §6.1 records[] | 建卡/补卡 |
| `archive.custodian_ref` | §6.2 | 判角色/类型；准入四问；建卡/补卡 |
| `archive.custody_kind` | §6.2 | 判角色/类型；准入四问；建卡/补卡 |
| `archive.summary` | §6.2 | 建卡/补卡 |
| `archive.related_unit_refs` | §6.2 | 建卡/补卡 |
| `archive.derived_from` | §6.2 | 建卡/补卡 |
| `archive.holdings` | §6.2 holdings[] | 建卡/补卡 |
| `archive.holdings.item_ref` | §6.2 holdings[] | 准入四问；建卡/补卡 |
| `archive.holdings.item_kind` | §6.2 holdings[] | 准入四问；建卡/补卡 |
| `archive.holdings.period` | §6.2 holdings[] | 建卡/补卡 |
| `archive.holdings.condition` | §6.2 holdings[] | 准入四问；建卡/补卡 |
| `archive.holdings.note` | §6.2 holdings[] | 建卡/补卡 |
| `archive.entries` | §6.2 entries[] | 建卡/补卡 |
| `archive.entries.entry_ref` | §6.2 entries[] | 建卡/补卡 |
| `archive.entries.entry_title` | §6.2 entries[] | 准入四问；建卡/补卡 |
| `archive.entries.medium` | §6.2 entries[] | 准入四问；建卡/补卡 |
| `archive.entries.issued_at` | §6.2 entries[] | 建卡/补卡 |
| `archive.entries.issuer_ref` | §6.2 entries[] | 建卡/补卡 |
| `archive.entries.evidence_ref` | §6.2 entries[] | 准入四问；建卡/补卡 |
| `archive.entries.note` | §6.2 entries[] | 建卡/补卡 |
| `polity.authority_bearer_refs` | §6.3 | 判角色/类型；准入四问；建卡/补卡 |
| `polity.legitimation` | §6.3 | 判角色/类型；准入四问；建卡/补卡 |
| `polity.succession_rule` | §6.3 | 判角色/类型；建卡/补卡 |
| `polity.jurisdiction_territory_refs` | §6.3 | 判角色/类型；建卡/补卡 |
| `polity.jurisdiction_note` | §6.3 | 判角色/类型；建卡/补卡 |
| `polity.fiscal_basis` | §6.3 | 判角色/类型；建卡/补卡 |
| `polity.seat_ref` | §6.3 | 判角色/类型；建卡/补卡 |
| `polity.procedure_unit_refs` | §6.3 | 判角色/类型；建卡/补卡 |
| `polity.related_unit_refs` | §6.3 | 建卡/补卡 |
| `polity.summary` | §6.3 | 建卡/补卡 |
| `polity.derived_from` | §6.3 | 建卡/补卡 |
| `polity.procedure` | §6.3 procedure[] | 建卡/补卡 |
| `polity.procedure.kind` | §6.3 procedure[] | 准入四问；建卡/补卡 |
| `polity.procedure.actor_refs` | §6.3 procedure[] | 准入四问；建卡/补卡 |
| `polity.procedure.note` | §6.3 procedure[] | 准入四问；建卡/补卡 |
| `polity.procedure.evidence_ref` | §6.3 procedure[] | 准入四问；建卡/补卡 |
| `architecture.site_ref` | §6.4 | 判角色/类型；准入四问；建卡/补卡 |
| `architecture.footprint_area` | §6.4 | 判角色/类型；建卡/补卡 |
| `architecture.storey_count` | §6.4 | 判角色/类型；建卡/补卡 |
| `architecture.function_primary` | §6.4 | 判角色/类型；准入四问；建卡/补卡 |
| `architecture.condition` | §6.4 | 判角色/类型；准入四问；建卡/补卡 |
| `architecture.related_unit_refs` | §6.4 | 建卡/补卡 |
| `architecture.summary` | §6.4 | 建卡/补卡 |
| `architecture.derived_from` | §6.4 | 建卡/补卡 |
| `architecture.construction_phases` | §6.4 construction_phases[] | 建卡/补卡 |
| `architecture.construction_phases.period` | §6.4 construction_phases[] | 准入四问；建卡/补卡 |
| `architecture.construction_phases.change_kind` | §6.4 construction_phases[] | 准入四问；建卡/补卡 |
| `architecture.construction_phases.sponsor_ref` | §6.4 construction_phases[] | 建卡/补卡 |
| `architecture.construction_phases.note` | §6.4 construction_phases[] | 建卡/补卡 |
| `architecture.construction_phases.evidence_ref` | §6.4 construction_phases[] | 准入四问；建卡/补卡 |
| `architecture.function_history` | §6.4 function_history[] | 建卡/补卡 |
| `architecture.function_history.period` | §6.4 function_history[] | 准入四问；建卡/补卡 |
| `architecture.function_history.function` | §6.4 function_history[] | 准入四问；建卡/补卡 |
| `architecture.function_history.evidence_ref` | §6.4 function_history[] | 准入四问；建卡/补卡 |
| `architecture.function_history.note` | §6.4 function_history[] | 建卡/补卡 |
| `person.birth_at` | §6.5 | 判角色/类型；建卡/补卡 |
| `person.death_at` | §6.5 | 判角色/类型；建卡/补卡 |
| `person.gender` | §6.5 | 判角色/类型；建卡/补卡 |
| `person.origin_place_ref` | §6.5 | 判角色/类型；建卡/补卡 |
| `person.summary` | §6.5 | 建卡/补卡 |
| `person.related_unit_refs` | §6.5 | 建卡/补卡 |
| `person.derived_from` | §6.5 | 建卡/补卡 |
| `person.affiliations` | §6.5 affiliations[] | 建卡/补卡 |
| `person.affiliations.org_ref` | §6.5 affiliations[] | 准入四问；建卡/补卡 |
| `person.affiliations.role` | §6.5 affiliations[] | 准入四问；建卡/补卡 |
| `person.affiliations.period` | §6.5 affiliations[] | 建卡/补卡 |
| `person.affiliations.evidence_ref` | §6.5 affiliations[] | 准入四问；建卡/补卡 |
| `person.affiliations.note` | §6.5 affiliations[] | 建卡/补卡 |
| `institution.institution_kind` | §6.6 | 判角色/类型；准入四问；建卡/补卡 |
| `institution.founded_at` | §6.6 | 判角色/类型；建卡/补卡 |
| `institution.dissolved_at` | §6.6 | 判角色/类型；建卡/补卡 |
| `institution.seat_ref` | §6.6 | 判角色/类型；建卡/补卡 |
| `institution.parent_ref` | §6.6 | 判角色/类型；建卡/补卡 |
| `institution.summary` | §6.6 | 建卡/补卡 |
| `institution.related_unit_refs` | §6.6 | 建卡/补卡 |
| `institution.derived_from` | §6.6 | 建卡/补卡 |
| `institution.offices` | §6.6 offices[] | 建卡/补卡 |
| `institution.offices.office_name` | §6.6 offices[] | 准入四问；建卡/补卡 |
| `institution.offices.holder_refs` | §6.6 offices[] | 建卡/补卡 |
| `institution.offices.period` | §6.6 offices[] | 建卡/补卡 |
| `institution.offices.evidence_ref` | §6.6 offices[] | 准入四问；建卡/补卡 |
| `institution.offices.note` | §6.6 offices[] | 建卡/补卡 |
| `place.place_kind` | §6.7 | 判角色/类型；准入四问；建卡/补卡 |
| `place.existed_period` | §6.7 | 判角色/类型；建卡/补卡 |
| `place.admin_parent_ref` | §6.7 | 判角色/类型；建卡/补卡 |
| `place.coord_lat` | §6.7 | 判角色/类型；建卡/补卡 |
| `place.coord_lng` | §6.7 | 判角色/类型；建卡/补卡 |
| `place.summary` | §6.7 | 建卡/补卡 |
| `place.related_unit_refs` | §6.7 | 建卡/补卡 |
| `place.derived_from` | §6.7 | 建卡/补卡 |
| `work.work_kind` | §6.9 | 判角色/类型；准入四问；建卡/补卡 |
| `work.creator_refs` | §6.9 | 判角色/类型；建卡/补卡 |
| `work.composed_at` | §6.9 | 判角色/类型；建卡/补卡 |
| `work.summary` | §6.9 | 建卡/补卡 |
| `work.related_unit_refs` | §6.9 | 建卡/补卡 |
| `work.derived_from` | §6.9 | 建卡/补卡 |
| `publication.work_ref` | §6.10 | 判角色/类型；准入四问；建卡/补卡 |
| `publication.medium` | §6.10 | 判角色/类型；准入四问；建卡/补卡 |
| `publication.issued_at` | §6.10 | 判角色/类型；建卡/补卡 |
| `publication.publisher_ref` | §6.10 | 判角色/类型；建卡/补卡 |
| `publication.abstract` | §6.10 | 建卡/补卡 |
| `publication.related_unit_refs` | §6.10 | 建卡/补卡 |
| `publication.derived_from` | §6.10 | 建卡/补卡 |
| `term.definition` | §6.11 | 准入四问；建卡/补卡 |
| `term.term_kind` | §6.11 | 判角色/类型；准入四问；建卡/补卡 |
| `term.parent_term_ref` | §6.11 | 判角色/类型；建卡/补卡 |
| `term.related_unit_refs` | §6.11 | 建卡/补卡 |
| `term.derived_from` | §6.11 | 建卡/补卡 |
| `procedure.procedure_kind` | §6.12 | 判角色/类型；准入四问；建卡/补卡 |
| `procedure.performer_refs` | §6.12 | 判角色/类型；建卡/补卡 |
| `procedure.period` | §6.12 | 判角色/类型；建卡/补卡 |
| `procedure.summary` | §6.12 | 建卡/补卡 |
| `procedure.related_unit_refs` | §6.12 | 建卡/补卡 |
| `procedure.derived_from` | §6.12 | 建卡/补卡 |
| `procedure.steps` | §6.12 steps[] | 建卡/补卡 |
| `procedure.steps.seq` | §6.12 steps[] | 准入四问；建卡/补卡 |
| `procedure.steps.action` | §6.12 steps[] | 准入四问；建卡/补卡 |
| `procedure.steps.actor_refs` | §6.12 steps[] | 建卡/补卡 |
| `procedure.steps.evidence_ref` | §6.12 steps[] | 准入四问；建卡/补卡 |
| `procedure.steps.note` | §6.12 steps[] | 建卡/补卡 |
| `event.event_kind` | §6.13 | 判角色/类型；准入四问；建卡/补卡 |
| `event.occurred_at` | §6.13 | 判角色/类型；准入四问；建卡/补卡 |
| `event.place_ref` | §6.13 | 判角色/类型；建卡/补卡 |
| `event.cause_refs` | §6.13 | 判角色/类型；建卡/补卡 |
| `event.outcome_refs` | §6.13 | 判角色/类型；建卡/补卡 |
| `event.summary` | §6.13 | 建卡/补卡 |
| `event.related_unit_refs` | §6.13 | 建卡/补卡 |
| `event.derived_from` | §6.13 | 建卡/补卡 |
| `event.participants` | §6.13 participants[] | 建卡/补卡 |
| `event.participants.actor_ref` | §6.13 participants[] | 准入四问；建卡/补卡 |
| `event.participants.role` | §6.13 participants[] | 准入四问；建卡/补卡 |
| `event.participants.evidence_ref` | §6.13 participants[] | 准入四问；建卡/补卡 |
| `event.participants.note` | §6.13 participants[] | 建卡/补卡 |
