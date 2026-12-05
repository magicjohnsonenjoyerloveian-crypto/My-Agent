#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 04-knowledge 的卡片生成知识图谱。

只读取已建成的 unit 卡片，不推断新关系、不补全缺失节点。
边的来源是卡内所有 *_ref / *_refs 字段（通用遍历，不写死字段名），
因此新增字段无需改本脚本；指向不存在 unit 的引用记为 dangling，不静默丢弃。

用法：
    python scripts/build_graph.py
    python scripts/build_graph.py --out 05-outputs/graph
"""

import argparse
import glob
import json
import os
import re
import sys

try:
    import yaml
except ImportError:
    sys.exit("缺少 pyyaml：pip install pyyaml")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWLEDGE = os.path.join(ROOT, "04-knowledge")
TYPES_FILE = os.path.join(KNOWLEDGE, "types.yaml")

# 不算图的字段：卡内证据链、溯源映射、容器元信息
SKIP_KEYS = {"evidence_ref", "evidence_refs", "derived_from", "provenance", "unit_id"}

TYPE_COLORS = {
    "civilization": "#8c6d4f",
    "family": "#b08968",
    "person": "#c1666b",
    "institution": "#4f6d7a",
    "polity": "#7a5c8e",
    "place": "#5b8c5a",
    "architecture": "#3f7d8c",
    "archive": "#8a7f5c",
    "work": "#b47b31",
    "publication": "#a05c9c",
    "term": "#4a6fa5",
    "procedure": "#5f7d8a",
    "event": "#c0713f",
}


def load_prefixes():
    """从 types.yaml 取 prefix -> type 映射（唯一凭据），不在此处另存一份。"""
    with open(TYPES_FILE, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    out = {}
    for t in data.get("types", []):
        p = t.get("prefix")
        if p:
            out[p] = t.get("name", p)
    return out


def unit_id_pattern(prefixes):
    return re.compile(r"^(?:%s)-\d{4}$" % "|".join(sorted(prefixes, key=len, reverse=True)))


def iter_cards():
    """遍历实际类型目录下的卡片。_quarantine / audit / migrations 不是 unit 源。"""
    for path in sorted(glob.glob(os.path.join(KNOWLEDGE, "*", "*.yaml"))):
        rel = os.path.relpath(path, KNOWLEDGE).replace(os.sep, "/")
        if rel.split("/")[0] in {"audit", "migrations", "other-pool", "_quarantine"}:
            continue
        with open(path, encoding="utf-8") as f:
            try:
                card = yaml.safe_load(f)
            except yaml.YAMLError as e:
                sys.exit("YAML 解析失败 %s: %s" % (rel, e))
        if isinstance(card, dict) and card.get("unit_id"):
            yield rel, card


def walk_refs(obj, path=""):
    """产出 (字段路径, 谓词, 引用值)。谓词取字段名去 _ref/_refs 与复数 s。"""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in SKIP_KEYS:
                continue
            here = "%s.%s" % (path, k) if path else k
            if ("ref" in k) and not isinstance(v, (dict, list)):
                yield here, k, v
            elif ("ref" in k) and isinstance(v, list):
                for item in v:
                    if isinstance(item, str):
                        yield here, k, item
            else:
                for got in walk_refs(v, here):
                    yield got
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            for got in walk_refs(item, "%s[%d]" % (path, i)):
                yield got


def predicate(field):
    name = field.rsplit(".", 1)[-1]
    name = re.sub(r"\[\d+\]$", "", name)
    name = re.sub(r"_refs?$", "", name)
    return name or field


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join("05-outputs", "graph"))
    args = ap.parse_args()
    out_dir = args.out if os.path.isabs(args.out) else os.path.join(ROOT, args.out)
    os.makedirs(out_dir, exist_ok=True)

    prefixes = load_prefixes()
    id_re = unit_id_pattern(prefixes)
    type_of = lambda uid: prefixes.get(uid.split("-")[0], "unknown")

    nodes, index = [], {}
    for rel, card in iter_cards():
        uid = str(card["unit_id"])
        node = {
            "id": uid,
            "label": str(card.get("label", uid)),
            "type": type_of(uid),
            "file": "04-knowledge/" + rel,
            "version": card.get("version"),
            "evidence_status": card.get("evidence_status"),
            "summary": (card.get("summary") or "").strip(),
            "citations": sorted(
                {(p.get("citation") or "") for p in (card.get("provenance") or []) if isinstance(p, dict)}
                - {""}
            ),
        }
        if card.get("label_alt"):
            node["label_alt"] = card["label_alt"]
        nodes.append(node)
        index[uid] = node

    edges, dangling, unresolved, seen = [], [], [], set()
    for rel, card in iter_cards():
        src = str(card["unit_id"])
        for field, key, val in walk_refs(card):
            if not isinstance(val, str):
                continue
            v = val.strip()
            if v.startswith("unresolved:"):
                unresolved.append({"from": src, "field": field, "value": v})
                continue
            if not id_re.match(v):
                continue  # 不是 unit 引用（如 provenance 内部编号）
            pred = predicate(field)
            if v not in index:
                dangling.append({"from": src, "field": field, "to": v, "predicate": pred})
                continue
            sig = (src, v, pred)
            if sig in seen:
                continue
            seen.add(sig)
            edges.append({"source": src, "target": v, "predicate": pred, "field": field})

    meta = {
        "generated_from": "04-knowledge/*/*.yaml",
        "card_count": len(nodes),
        "edge_count": len(edges),
        "by_type": {},
        "isolated": [n["id"] for n in nodes if not any(
            e["source"] == n["id"] or e["target"] == n["id"] for e in edges)],
        "dangling": dangling,
        "unresolved": unresolved,
    }
    for n in nodes:
        meta["by_type"][n["type"]] = meta["by_type"].get(n["type"], 0) + 1

    data = {"meta": meta, "nodes": nodes, "edges": edges, "colors": TYPE_COLORS}

    with open(os.path.join(out_dir, "graph.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    with open(os.path.join(out_dir, "graph.dot"), "w", encoding="utf-8") as f:
        f.write('digraph knowledge {\n  rankdir=LR;\n  node [shape=box, style=rounded];\n')
        for n in nodes:
            f.write('  "%s" [label="%s\\n%s"];\n' % (n["id"], n["label"], n["type"]))
        for e in edges:
            f.write('  "%s" -> "%s" [label="%s"];\n' % (e["source"], e["target"], e["predicate"]))
        f.write("}\n")

    with open(os.path.join(out_dir, "graph.html"), "w", encoding="utf-8") as f:
        f.write(render_html(data))

    print("卡 %d 张，边 %d 条，孤立节点 %d 个" % (len(nodes), len(edges), len(meta["isolated"])))
    print("按类型:", ", ".join("%s=%d" % kv for kv in sorted(meta["by_type"].items())))
    if dangling:
        print("dangling %d 条（指向不存在的 unit）:" % len(dangling))
        for d in dangling:
            print("  %s --%s--> %s" % (d["from"], d["predicate"], d["to"]))
    if unresolved:
        print("unresolved %d 条:" % len(unresolved))
        for u in unresolved:
            print("  %s.%s = %s" % (u["from"], u["field"], u["value"]))
    print("输出:", os.path.relpath(out_dir, ROOT))
    return 0


def render_html(data):
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return HTML_TEMPLATE.replace("__DATA__", payload)


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>知识图谱</title>
<style>
  :root{--bg:#faf8f5;--panel:#fff;--ink:#2c2a27;--mute:#8a8279;--line:#e6e0d8;}
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--ink);
       font:14px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif;overflow:hidden}
  #wrap{display:flex;height:100vh}
  #stage{flex:1;position:relative;cursor:grab}
  #stage.drag{cursor:grabbing}
  canvas{display:block}
  #hud{position:absolute;left:20px;top:18px;max-width:300px;pointer-events:none}
  #hud h1{font-size:15px;margin:0 0 4px;font-weight:600;letter-spacing:.3px}
  #hud p{margin:0;color:var(--mute);font-size:12px}
  #legend{position:absolute;left:20px;bottom:18px;display:flex;gap:12px;flex-wrap:wrap;max-width:60%}
  .lg{display:flex;align-items:center;gap:5px;font-size:12px;color:var(--mute);cursor:pointer;user-select:none}
  .lg i{width:9px;height:9px;border-radius:50%;display:block}
  .lg.off{opacity:.32}
  #side{width:330px;background:var(--panel);border-left:1px solid var(--line);
        padding:24px;overflow-y:auto}
  #side h2{font-size:16px;margin:0 0 2px;line-height:1.35}
  #side .id{font:12px ui-monospace,Consolas,monospace;color:var(--mute);margin-bottom:14px}
  #side .tag{display:inline-block;font-size:11px;padding:2px 8px;border-radius:10px;
             color:#fff;margin-bottom:14px}
  #side dl{margin:0 0 14px;font-size:13px}
  #side dt{color:var(--mute);font-size:11px;margin-top:10px;letter-spacing:.5px}
  #side dd{margin:2px 0 0}
  #side .sum{font-size:13px;line-height:1.7;background:#fbf9f6;border-left:2px solid var(--line);
              padding:10px 12px;border-radius:0 4px 4px 0}
  #side .rel{font-size:12.5px;padding:6px 0;border-bottom:1px dashed var(--line);cursor:pointer}
  #side .rel:hover{color:#8a5a20}
  #side .rel span{color:var(--mute)}
  .hint{color:var(--mute);font-size:12px;text-align:center;padding-top:80px;line-height:2}
</style></head>
<body><div id="wrap">
<div id="stage"><canvas id="cv"></canvas>
  <div id="hud"><h1>知识图谱</h1><p id="stat"></p></div>
  <div id="legend"></div>
</div>
<div id="side"><div class="hint">点一个节点<br>看它的类型、摘要与关系</div></div>
</div>
<script>
const DATA = __DATA__;
const COLORS = DATA.colors, NODES = DATA.nodes, EDGES = DATA.edges;
const byId = {}; NODES.forEach(n=>byId[n.id]=n);

const cv = document.getElementById('cv'), ctx = cv.getContext('2d');
const stage = document.getElementById('stage');
let W=0,H=0,DPR=Math.min(devicePixelRatio||1,2);
function resize(){W=stage.clientWidth;H=stage.clientHeight;
  cv.width=W*DPR;cv.height=H*DPR;cv.style.width=W+'px';cv.style.height=H+'px';
  ctx.setTransform(DPR,0,0,DPR,0,0);}
resize(); addEventListener('resize',()=>{resize();});

// 初始化位置：按类型分扇区，避免全挤在中心
const types = [...new Set(NODES.map(n=>n.type))];
const buckets = {}; types.forEach((t,i)=>buckets[t]=i);
NODES.forEach((n,i)=>{
  const a = (buckets[n.type]/types.length)*Math.PI*2 + i*0.7;
  const r = 120 + (i%7)*38;
  n.x = W/2 + Math.cos(a)*r; n.y = H/2 + Math.sin(a)*r;
  n.vx=0; n.vy=0;
  n.deg = 0;
});
EDGES.forEach(e=>{ if(byId[e.source])byId[e.source].deg++; if(byId[e.target])byId[e.target].deg++; });
NODES.forEach(n=>{ n.r = 5 + Math.min(9, Math.sqrt(n.deg)*3.2); });

// 力导向
function tick(){
  const k = 0.008, rep = 11000, damp = 0.85;
  for(let i=0;i<NODES.length;i++){
    const a=NODES[i];
    for(let j=i+1;j<NODES.length;j++){
      const b=NODES[j];
      let dx=b.x-a.x, dy=b.y-a.y, d2=dx*dx+dy*dy;
      if(d2<1) {dx=Math.random()-.5; dy=Math.random()-.5; d2=1;}
      const d=Math.sqrt(d2), f=rep/d2;
      const fx=dx/d*f, fy=dy/d*f;
      a.vx-=fx; a.vy-=fy; b.vx+=fx; b.vy+=fy;
    }
  }
  EDGES.forEach(e=>{
    const a=byId[e.source], b=byId[e.target]; if(!a||!b)return;
    const dx=b.x-a.x, dy=b.y-a.y, d=Math.hypot(dx,dy)||1, f=(d-110)*k;
    const fx=dx/d*f, fy=dy/d*f;
    a.vx+=fx; a.vy+=fy; b.vx-=fx; b.vy-=fy;
  });
  NODES.forEach(n=>{
    n.vx += (W/2-n.x)*0.0006; n.vy += (H/2-n.y)*0.0006;
    n.vx*=damp; n.vy*=damp;
    n.x+=n.vx; n.y+=n.vy;
    const pad=40;
    n.x=Math.max(pad,Math.min(W-pad,n.x)); n.y=Math.max(pad,Math.min(H-pad,n.y));
  });
}

let hover=null, active=null, hidden=new Set(), alpha=1;
function visible(n){return !hidden.has(n.type);}
function draw(){
  ctx.clearRect(0,0,W,H);
  EDGES.forEach(e=>{
    const a=byId[e.source], b=byId[e.target]; if(!a||!b)return;
    if(!visible(a)||!visible(b))return;
    const lit = active && (a.id===active||b.id===active);
    ctx.strokeStyle = lit? 'rgba(160,110,60,.75)' : 'rgba(140,130,115,.20)';
    ctx.lineWidth = lit? 1.6 : 1;
    ctx.beginPath(); ctx.moveTo(a.x,a.y); ctx.lineTo(b.x,b.y); ctx.stroke();
    if(lit){
      const mx=(a.x+b.x)/2, my=(a.y+b.y)/2;
      ctx.fillStyle='#8a6a45'; ctx.font='11px sans-serif'; ctx.textAlign='center';
      ctx.fillText(e.predicate, mx, my-3);
    }
  });
  const boxes=[];
  NODES.forEach(n=>{
    if(!visible(n))return;
    const c = COLORS[n.type] || '#888';
    const isOn = active===n.id || (active && EDGES.some(e=>
        (e.source===active&&e.target===n.id)||(e.target===active&&e.source===n.id)));
    ctx.beginPath(); ctx.arc(n.x,n.y,n.r,0,7);
    ctx.fillStyle = c; ctx.globalAlpha = active && !isOn ? .25 : 1;
    ctx.fill();
    if(hover===n.id || active===n.id){
      ctx.lineWidth=2; ctx.strokeStyle='#fff'; ctx.stroke();
      ctx.lineWidth=1; ctx.strokeStyle=c; ctx.beginPath();
      ctx.arc(n.x,n.y,n.r+3,0,7); ctx.stroke();
    }
    ctx.globalAlpha=1;
  });

  // 标签单独一遍：度数高的先占位，被压住的不画
  const order = NODES.filter(visible).slice().sort((a,b)=>{
    const A = (active && a.id===active)?1e6:a.deg, B = (active && b.id===active)?1e6:b.deg;
    return B-A;
  });
  order.forEach(n=>{
    const isOn = active===n.id || (active && EDGES.some(e=>
        (e.source===active&&e.target===n.id)||(e.target===active&&e.source===n.id)));
    ctx.font='12px -apple-system,"Microsoft YaHei",sans-serif';
    const w = ctx.measureText(n.label).width, ly = n.y+n.r+5;
    const box = [n.x-w/2-5, ly-2, w+10, 18];
    const clash = boxes.some(b=> box[0]<b[0]+b[2] && box[0]+box[2]>b[0] &&
                                box[1]<b[1]+b[3] && box[1]+box[3]>b[1]);
    const force = hover===n.id || active===n.id || (active && isOn);
    if(clash && !force) return;
    boxes.push(box);
    ctx.globalAlpha = active && !isOn ? .22 : 1;
    ctx.textAlign='center'; ctx.textBaseline='top';
    ctx.lineWidth=3; ctx.strokeStyle='rgba(250,248,245,.92)';
    ctx.strokeText(n.label, n.x, ly);
    ctx.fillStyle='#3a3631'; ctx.fillText(n.label, n.x, ly);
    ctx.globalAlpha=1;
  });
}
function loop(){ if(alpha>0.02){tick(); alpha*=0.995;} draw(); requestAnimationFrame(loop); }
loop();

function pick(mx,my){
  let best=null,bd=1e9;
  NODES.forEach(n=>{ if(!visible(n))return;
    const d=Math.hypot(n.x-mx,n.y-my);
    if(d<n.r+7 && d<bd){bd=d;best=n;} });
  return best;
}
stage.addEventListener('mousemove',e=>{
  const r=cv.getBoundingClientRect(), hit=pick(e.clientX-r.left,e.clientY-r.top);
  const id=hit?hit.id:null;
  if(id!==hover){hover=id; stage.style.cursor=hit?'pointer':'grab';}
});
stage.addEventListener('click',e=>{
  const r=cv.getBoundingClientRect(), hit=pick(e.clientX-r.left,e.clientY-r.top);
  if(hit){show(hit); active=hit.id;} else {active=null;}
});

function show(n){
  const rel = EDGES.filter(e=>e.source===n.id||e.target===n.id);
  const color = COLORS[n.type]||'#888';
  let h = '<h2>'+esc(n.label)+'</h2><div class="id">'+esc(n.id)+
          (n.label_alt?' · '+esc(n.label_alt):'')+'</div>'+
          '<span class="tag" style="background:'+color+'">'+n.type+'</span>';
  h += '<dl><dt>关联</dt><dd>'+rel.length+' 条</dd>';
  if(n.citations && n.citations.length) h += '<dt>来源</dt><dd>'+n.citations.map(esc).join('<br>')+'</dd>';
  if(n.version) h += '<dt>版本</dt><dd>v'+n.version+(n.evidence_status?' · '+esc(String(n.evidence_status)):'')+'</dd>';
  h += '</dl>';
  if(n.summary) h += '<div class="sum">'+esc(n.summary)+'</div>';
  if(rel.length){
    h += '<dl><dt>关系</dt></dl>';
    rel.forEach(e=>{
      const out = e.source===n.id;
      const other = out? e.target : e.source;
      const o = byId[other]||{label:other,type:'?'};
      h += '<div class="rel" data-go="'+esc(other)+'"><span>'+(out?'→ ':'← ')+esc(e.predicate)+
           '</span> '+esc(o.label)+'</div>';
    });
  }
  const side=document.getElementById('side'); side.innerHTML=h;
  side.querySelectorAll('[data-go]').forEach(el=>el.onclick=()=>{
    const t=byId[el.dataset.go]; if(t){show(t); active=t.id;}
  });
}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}

// 图例可点击：隐藏/显示某类型
const legend=document.getElementById('legend');
types.forEach(t=>{
  const d=document.createElement('div'); d.className='lg';
  d.innerHTML='<i style="background:'+(COLORS[t]||'#888')+'"></i>'+t;
  d.onclick=()=>{ hidden.has(t)?hidden.delete(t):hidden.add(t);
    d.classList.toggle('off'); };
  legend.appendChild(d);
});
document.getElementById('stat').textContent =
  DATA.meta.card_count+' 张卡 · '+DATA.meta.edge_count+' 条关系 · 图例可点开关';
</script></body></html>
"""

if __name__ == "__main__":
    sys.exit(main())
