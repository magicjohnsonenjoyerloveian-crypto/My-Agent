# -*- coding: utf-8 -*-
"""只读：把账本中 533 项 deferred 摊开成三份互补清单。
  - deferred-533.html : 自包含可筛选浏览页（搜索 / 类型 / 章节 / KM / 仅 RD 复核）
  - deferred-533.csv  : 全字段数据底稿（utf-8-sig，Excel 友好）
  - deferred-533.md   : 按 unit_type 分组的紧凑阅读清单
不改动账本、卡片、图或任何摄入数据。
"""
import json
import pathlib
import re
import csv
import collections

ROOT = pathlib.Path(__file__).resolve().parents[4]
PKG = ROOT / "03-processing" / "2026-margolin-world-design-history-i"
OUT = ROOT / "06-runtime" / "automation" / "wdhi-2026-12-05"
LEDGER = PKG / "candidate-ledger.jsonl"

rows = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
d = [r for r in rows if r["state"] == "deferred"]


def utype(r):
    p = r.get("payload", {})
    return p.get("unit_type") or r.get("unit_type") or r.get("candidate_type")


def km(r):
    return (r.get("payload", {}).get("knowledge_match") or {}).get("status", "?")


def locator(r):
    return ((r.get("payload", {}).get("provenance") or [{}])[0].get("locator") or "")


def chapter(loc):
    m = re.search(r"第(\d+)章", loc)
    if m:
        return "第%s章" % m.group(1)
    m = re.search(r"full(\d+)\.md", loc)
    if m:  # 02-sources/full1..3/ 对应第 1-3 章
        return "第%s章" % m.group(1)
    for k in ["主编序作者序", "导论", "目录", "前言", "附录", "参考文献"]:
        if k in loc:
            return k
    return "其他"


def source_lines(loc):
    m = re.search(r":(L[\d\-]+.*)$", loc)
    return m.group(1) if m else ""


def unc(r):
    return " / ".join(r.get("payload", {}).get("uncertainty") or [])


def reason(r):
    return (r.get("decision") or {}).get("reason", "") or ""


def reason_short(r):
    rr = reason(r)
    if "RD 复核" in rr:
        a = rr.find("RD 复核")
        b = rr.find("。按用户", a)
        seg = rr[a:b] if b > a else rr[a:]
        seg = seg.split("：", 1)[-1] if "：" in seg else seg
        seg = seg.replace("。。", "。").strip("。 ")
        return seg
    return rr.strip()


def coverage(r):
    m = re.search(r"已有\s*(\d+)\s*项 applied 候选覆盖（如\s*([^）]+)）", reason(r))
    return "%s 项 · %s" % (m.group(1), m.group(2)) if m else ""


items = []
for i, r in enumerate(sorted(d, key=lambda x: x["candidate_id"]), 1):
    p = r.get("payload", {})
    loc = locator(r)
    items.append({
        "idx": i,
        "id": r["candidate_id"],
        "utype": utype(r),
        "label": p.get("label") or "",
        "chapter": chapter(loc),
        "lines": source_lines(loc),
        "locator": loc,
        "km": km(r),
        "unc": unc(r),
        "summary": p.get("summary") or "",
        "reason": reason_short(r),
        "reason_full": reason(r),
        "coverage": coverage(r),
        "rd": "RD 复核" in json.dumps(r, ensure_ascii=False),
        "km_notes": (p.get("knowledge_match") or {}).get("notes") or "",
    })

# ---- 派生字段（机械判定，不做语义裁决）----
DOUBT_PAT = [
    ("同名区分", r"同名|同书|与.*区分|不.*合并|疑同书"),
    ("译名/拼写待核", r"译名|拼写|音译|英文名|拉丁|拼法|写法"),
    ("书目/版本身份待核", r"版本|出版|题名|书名|书目|刊名|首版|印本"),
    ("年代/纪年待核", r"年代|纪年|年份|卒年|生年|日期"),
    ("身份/归属待核", r"身份|作者|归属|是否|待核|不明|无法"),
    ("缺文/OCR/图版", r"OCR|缺文|缺句|图注|损坏|乱码|图版"),
    ("地理/政体/分类", r"地理|政体|分类|地域|文明|国别"),
]
for it in items:
    doubts = [name for name, pat in DOUBT_PAT if re.search(pat, it["unc"])]
    it["doubt_class"] = " / ".join(doubts) if doubts else "未分类"
    it["doubt_primary"] = doubts[0] if doubts else "未分类"
    m = re.search(r"(\d+)\s*项", it["coverage"])
    it["coverage_n"] = int(m.group(1)) if m else 0
    if it["coverage"]:
        it["action_path"] = "关联既有卡（有覆盖线索）"
        it["priority"] = "P1"
    elif it["km"] == "novel":
        it["action_path"] = "回源核名后新建（全库零命中）"
        it["priority"] = "P2"
    elif it["km"] == "potential_duplicate":
        it["action_path"] = "人工判重"
        it["priority"] = "P3"
    elif it["km"] == "potential_conflict":
        it["action_path"] = "人工定夺冲突"
        it["priority"] = "P3"
    else:
        it["action_path"] = "回源核查"
        it["priority"] = "P2"

# ---------- CSV ----------
csv_path = OUT / "deferred-533.csv"
with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "candidate_id", "unit_type", "label", "章节", "源文行",
                "完整定位", "km.status", "疑点UNC", "摘要", "暂缓原因(精简)",
                "暂缓原因(全文)", "同近源行已applied覆盖", "覆盖条数",
                "疑点主类", "疑点类型(全)", "消化路径", "建议优先级", "是否RD复核"])
    for it in items:
        w.writerow([it["idx"], it["id"], it["utype"], it["label"], it["chapter"],
                    it["lines"], it["locator"], it["km"], it["unc"], it["summary"],
                    it["reason"], it["reason_full"], it["coverage"], it["coverage_n"],
                    it["doubt_primary"], it["doubt_class"], it["action_path"],
                    it["priority"], "是" if it["rd"] else "否"])

# ---------- Markdown ----------
md = ["# 533 项 deferred 清单（只读摊开，2026-12-07）", "",
      "> 全部 %d 项，按 unit_type 分组；每项含 ID / 概括名 / 源文行 / 疑点 / 暂缓原因。" % len(items),
      "> 本清单纯只读，不改动账本、卡片、图或任何摄入数据。", ""]
groups = {}
for it in items:
    groups.setdefault(it["utype"], []).append(it)
for t in sorted(groups, key=lambda k: -len(groups[k])):
    g = groups[t]
    md.append("## %s（%d 项）" % (t, len(g)))
    md.append("")
    for it in g:
        md.append("- **%s** `%s` · %s · %s · %s · %s" % (
            it["label"] or "(无 label)", it["id"], it["chapter"], it["lines"] or "无行号",
            it["priority"], it["action_path"]))
        md.append("  - 疑点[%s]：%s" % (it["doubt_primary"], it["unc"] or "—"))
        md.append("  - 暂缓：%s" % (it["reason"] or "—"))
        if it["coverage"]:
            md.append("  - 同/近源行已有 applied 覆盖（%d 项）：%s" % (it["coverage_n"], it["coverage"]))
    md.append("")
(OUT / "deferred-533.md").write_text("\n".join(md), encoding="utf-8")

# ---------- HTML ----------
data_json = json.dumps(items, ensure_ascii=False).replace("<", "\\u003c")

html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>533 项 deferred 清单 · 世界设计史 I</title>
<style>
:root{color-scheme:light dark;--bg:#fff;--fg:#1b1d21;--muted:#6b7280;--border:#e5e7eb;--card:#f6f7f9;--accent:#2563eb;--chip:#eef2ff}
@media (prefers-color-scheme:dark){:root{--bg:#16181d;--fg:#e6e7ea;--muted:#9aa0aa;--border:#2c3038;--card:#1e2128;--accent:#7aa2ff;--chip:#232a3d}}
*{box-sizing:border-box}
body{margin:0;padding:22px 24px 60px;font:13px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;background:var(--bg);color:var(--fg)}
h1{font-size:17px;font-weight:600;margin:0 0 4px}
.sub{color:var(--muted);font-size:12px;margin-bottom:18px}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:18px}
.stat{background:var(--card);border:1px solid var(--border);border-radius:9px;padding:9px 14px;min-width:96px}
.stat b{display:block;font-size:19px;font-weight:600}
.stat span{color:var(--muted);font-size:11px}
.ctrl{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:10px;align-items:center}
input,select{font:inherit;padding:6px 9px;color:var(--fg);background:var(--bg);border:1px solid var(--border);border-radius:7px;outline:none}
input:focus,select:focus{border-color:var(--accent)}
input[type=text]{min-width:260px}
label.ck{display:flex;align-items:center;gap:5px;color:var(--muted);font-size:12px;cursor:pointer}
.count{color:var(--muted);font-size:12px;margin:0 0 8px}
table{width:100%;border-collapse:collapse;font-size:12px}
th,td{text-align:left;padding:7px 9px;border-bottom:1px solid var(--border);vertical-align:top}
th{position:sticky;top:0;background:var(--card);color:var(--muted);font-weight:600;z-index:1;white-space:nowrap}
tr:hover td{background:var(--card)}
td.n{color:var(--muted);white-space:nowrap;width:34px}
td.id{font-family:ui-monospace,Menlo,Consolas,monospace;white-space:nowrap;color:var(--muted)}
td.tp{white-space:nowrap}
.chip{display:inline-block;background:var(--chip);color:var(--accent);border-radius:5px;padding:0 6px;font-size:11px}
td.lb{max-width:230px;font-weight:600}
td.ch{white-space:nowrap;color:var(--muted)}
td.dt{max-width:420px;color:var(--muted)}
td.dt .u{color:var(--fg)}
.kmu{color:var(--muted);font-size:11px;white-space:nowrap}
.rd{color:var(--accent);font-size:11px}
.pri{display:inline-block;border-radius:5px;padding:0 6px;font-size:11px;font-weight:600}
.pri1{background:var(--chip);color:var(--accent)}
.pri2{background:var(--muted);color:var(--fg)}
.pri3{background:var(--card);color:var(--muted);border:1px solid var(--border)}
.doubt{font-size:11px;color:var(--muted)}
a{color:var(--accent);text-decoration:none}
</style></head><body>
<h1>533 项 deferred 清单</h1>
<div class="sub">《世界设计史 I》(Margolin) 摄入 · 用户 2026-12-06 口径判为「疑点暂缓」的候选项 · 只读摊开，不改动任何摄入数据</div>
<div class="stats" id="stats"></div>
<div class="ctrl">
  <input type="text" id="q" placeholder="搜索 ID / 概括名 / 疑点 / 暂缓原因…">
  <select id="pri"><option value="">全部优先级</option></select>
  <select id="act"><option value="">全部消化路径</option></select>
  <select id="dbt"><option value="">全部疑点主类</option></select>
  <select id="tp"><option value="">全部类型</option></select>
  <select id="ch"><option value="">全部章节</option></select>
  <select id="km"><option value="">全部 km</option></select>
  <label class="ck"><input type="checkbox" id="rd"> 仅 RD 复核(410)</label>
</div>
<div class="count" id="count"></div>
<table><thead><tr>
<th>#</th><th>优先级</th><th>candidate_id</th><th>类型</th><th>概括名 / 题名</th><th>章节·行</th><th>疑点 UNC · 暂缓原因</th>
</tr></thead><tbody id="tb"></tbody></table>
<script>
const DATA = __DATA__;
const uniq = (k)=>[...new Set(DATA.map(d=>d[k]))].sort((a,b)=>String(a).localeCompare(String(b),'zh'));
const fill=(id,arr)=>{const s=document.getElementById(id);arr.forEach(v=>{const o=document.createElement('option');o.value=v;o.textContent=v;s.appendChild(o)})};
fill('pri',uniq('priority'));fill('act',uniq('action_path'));fill('dbt',uniq('doubt_primary'));
fill('tp',uniq('utype'));fill('ch',uniq('chapter'));fill('km',uniq('km'));
const esc=s=>String(s||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const stat=(label,n)=>'<div class="stat"><b>'+n+'</b><span>'+label+'</span></div>';
(function(){const by={};DATA.forEach(d=>by[d.utype]=(by[d.utype]||0)+1);
let h=stat('总计 deferred',DATA.length)+stat('RD 复核新增',DATA.filter(d=>d.rd).length)+stat('原始暂缓',DATA.filter(d=>!d.rd).length);
Object.keys(by).sort((a,b)=>by[b]-by[a]).slice(0,8).forEach(k=>h+=stat(k,by[k]));
document.getElementById('stats').innerHTML=h})();
function render(){
  const q=document.getElementById('q').value.trim().toLowerCase();
  const tp=document.getElementById('tp').value,ch=document.getElementById('ch').value,km=document.getElementById('km').value;
  const pri=document.getElementById('pri').value,act=document.getElementById('act').value,dbt=document.getElementById('dbt').value;
  const rd=document.getElementById('rd').checked;
  const list=DATA.filter(d=>{
    if(tp&&d.utype!==tp)return false;if(ch&&d.chapter!==ch)return false;if(km&&d.km!==km)return false;
    if(pri&&d.priority!==pri)return false;if(act&&d.action_path!==act)return false;if(dbt&&d.doubt_primary!==dbt)return false;
    if(rd&&!d.rd)return false;
    if(q){const s=(d.id+' '+d.label+' '+d.unc+' '+d.reason+' '+d.locator+' '+d.doubt_class).toLowerCase();if(s.indexOf(q)<0)return false}
    return true});
  document.getElementById('count').textContent='显示 '+list.length+' / '+DATA.length+' 项';
  document.getElementById('tb').innerHTML=list.map(d=>'<tr>'
    +'<td class="n">'+d.idx+'</td>'
    +'<td class="n"><span class="pri pri'+d.priority.slice(1)+'">'+d.priority+'</span></td>'
    +'<td class="id">'+esc(d.id)+'</td>'
    +'<td class="tp"><span class="chip">'+esc(d.utype)+'</span></td>'
    +'<td class="lb">'+esc(d.label)+'</td>'
    +'<td class="ch">'+esc(d.chapter)+(d.lines?'<br>'+esc(d.lines):'')+'</td>'
    +'<td class="dt"><span class="doubt">'+esc(d.doubt_primary)+'</span> · <span class="u">'+esc(d.unc)+'</span>'
      +(d.reason?'<br>'+esc(d.reason):'')
      +(d.coverage?'<br><span class="kmu">覆盖 '+d.coverage_n+' 项 · '+esc(d.coverage)+'</span>':'')
      +'<br><span class="kmu">路径 '+esc(d.action_path)+' ['+esc(d.km)+']</span>'+(d.rd?'<span class="rd"> · RD复核</span>':'')
    +'</td></tr>').join('');
}
['q','pri','act','dbt','tp','ch','km','rd'].forEach(id=>document.getElementById(id).addEventListener('input',render));
render();
</script></body></html>
"""
html = html.replace("__DATA__", data_json)
(OUT / "deferred-533.html").write_text(html, encoding="utf-8")

print("deferred:", len(items))
print("CSV :", csv_path.name, csv_path.stat().st_size, "bytes")
print("MD  :", (OUT / "deferred-533.md").stat().st_size, "bytes")
print("HTML:", (OUT / "deferred-533.html").stat().st_size, "bytes")
print("by utype:", {t: len(g) for t, g in sorted(groups.items(), key=lambda x: -len(x[1]))})
print("by priority:", dict(collections.Counter(i["priority"] for i in items)))
print("by action_path:", dict(collections.Counter(i["action_path"] for i in items)))
print("by doubt_primary:", dict(collections.Counter(i["doubt_primary"] for i in items)))
print("by chapter:", dict(sorted(
    {c: sum(1 for i in items if i["chapter"] == c) for c in set(i["chapter"] for i in items)}.items(),
    key=lambda x: -x[1])[:8]))
