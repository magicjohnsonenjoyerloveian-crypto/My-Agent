# 知识图谱数据格式规范

## JSON 结构

```json
{
  "nodes": [{
    "id": "string",
    "title": "中文标题",
    "name_en": "English Name",
    "type": "<当前 taxonomy 中的 KU 类型>",
    "type_zh": "中文类型名",
    "color": "#HEX",
    "tags": ["标签1", "标签2"],
    "confidence": "high|medium|low",
    "consensus": "confirmed|tentative|debated",
    "sub_type": "子类型",
    "source_count": 1,
    "evidence_status": "验证状态",
    "primary_domain": "领域 slug",
    "secondary_domains": ["次级领域 slug"],
    "primary_dimension": "维度代码",
    "primary_theme": "Theme 稳定代码",
    "secondary_themes": ["次级 Theme 代码"],
    "role_in_theme": "Theme 内角色",
    "topic_memberships": [{"topic": "Topic 代码", "theme": "父 Theme", "role": "成员角色"}],
    "hierarchy_scope_note": "层级适用范围说明",
    "description": "简短描述",
    "path": "相对路径"
  }],
  "links": [{
    "source": "node_id",
    "target": "node_id",
    "relation_type": "权威 relation vocabulary 中的关系类型",
    "relation_source": "explicit|inferred_by_rule|migrated_from_related",
    "review_status": "关系审查状态",
    "confidence": "high|medium|low",
    "evidence_ref": {}
  }],
  "structure": {
    "domains": [{"id": "<domain-slug>", "code": "<domain-slug>", "title": "..."}],
    "dimensions": [{"id": "<dimension-id>", "code": "<dimension-code>", "title": "..."}],
    "themes": [{"id": "<theme-id>", "code": "<theme-code>", "title": "..."}],
    "topics": [{"id": "<topic-id>", "code": "<topic-code>", "parent_theme": "<theme-code>", "title": "..."}]
  },
  "stats": {
    "total_nodes": 0,
    "total_links": 0,
    "relation_index_total": 0,
    "skipped_non_unit_relations": 0,
    "by_type": {"person": 0, "family": 0, "institution": 0, "place": 0, "polity": 0, "civilization": 0, "work": 0, "architecture": 0, "publication": 0, "archive": 0, "term": 0, "procedure": 0, "event": 0},
    "hierarchy": {
      "domain_assigned": 0,
      "dimension_assigned": 0,
      "theme_assigned": 0,
      "topic_assigned": 0
    },
    "structure_nodes": {"domains": 0, "dimensions": 0, "themes": 0, "topics": 0}
  }
}
```

> `type` 与 `by_type` 必须与 `01-domain/taxonomy-registry.md` 当前登记的类型一致；类型变更时同步更新本 schema 与颜色映射。
> other pool 记录不是 KU，不进入 `nodes`、`by_type` 或任何类型统计。

## 数据生成器

`scripts/build_knowledge_graph_data.py`（Step 3 落地）— 从 `04-knowledge/units/` 提取全部知识元，
读取 `04-knowledge/structure/` 的正式层级，以 `04-knowledge/quality/relation-index.yml` 为唯一关系来源，并只生成：

- `05-outputs/knowledge-graph-data.json`：机器可读 JSON。
- `05-outputs/knowledge-graph-data.js`：供 `file://` 直接打开 HTML 时读取的同内容脚本。

## 展示实现与依赖

- `05-outputs/vendor/d3.v7.9.0.min.js`：固定版本的本地 D3 运行时；页面不得依赖远程脚本或字体。
- `05-outputs/knowledge-graph.html`：当前 D3 二维主入口，读取 `knowledge-graph-data.*`。
- `05-outputs/knowledge-graph-2d.html`：冻结的 D3 二维归档，读取独立的 `knowledge-graph-2d-data.*`。
- `05-outputs/knowledge-graph-2d-manifest.json`：冻结二维归档的入口、数据、D3 依赖与 SHA-256 边界。

`knowledge-graph-2d-manifest.json` 是用户输出完整性清单，不是 runtime R2 provenance manifest。它只约束冻结二维归档；`hash_mode: sha256-lf-normalized-v1` 要求计算前把 CRLF 规范化为 LF，以保证 Windows 与 Linux 检出一致。当前主入口的数据由生成器和 closure 管理。

层级字段只呈现仓库中已正式写入的挂载。缺失 `primary_theme` 的知识元进入"待组织空间"；缺失 `topic_memberships` 时不得根据相似度或画面需要虚构 Topic。

`structure.*[].id` 是结构文件的稳定 slug，显示与布局匹配必须优先使用 `code`。例如 Theme 文件 `<theme-slug>.md` 的 `id` 为文件名 slug，而正式层级键是 `code: <theme-code>`。
