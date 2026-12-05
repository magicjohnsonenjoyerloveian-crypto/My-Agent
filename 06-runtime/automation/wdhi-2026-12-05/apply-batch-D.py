"""Batch D write-back: chapter 2 term candidates (source-backed only).

One-shot, explicit candidate IDs. No bulk approve. Updates ledger + manifest
after writing cards; caller runs gates separately.
"""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PKG = ROOT / "03-processing" / "2026-margolin-world-design-history-i"
LEDGER = PKG / "candidate-ledger.jsonl"
MANIFEST = PKG / "manifest.json"
SRC = ROOT / "02-sources" / "full2" / "full2.md"
DATE = "2026-12-05"

# (candidate_id, unit_id, term_kind, definition, quote_line, label_alt)
ITEMS = [
    (
        "cand-wdhi-0281", "trm-0052", "概念",
        "腓尼基人对一种从海螺中提取的紫色印染布匹染料的称呼。材料称该染料为腓尼基独有的出口品，被称之为叙利亚紫。",
        76, [],
    ),
    (
        "cand-wdhi-0283", "trm-0053", "概念",
        "叙利亚北闪米特字母是腓尼基字母据以形成的字母系统。材料称腓尼基人在其基础上发明了被认为是首个字母文字系统的音标字母系统；具体谱系与首创判断材料未作定论。",
        97,
        [{"value": "North Semitic", "script": "en", "kind": "外文"}],
    ),
    (
        "cand-wdhi-0284", "trm-0054", "概念",
        "印度婆罗米字母是材料提及的可能由腓尼基字母形式变化而来的字母系统，但材料明确指出学界对此存在相当大争议，不写成确证派生关系。",
        97,
        [{"value": "Brahmi", "script": "en", "kind": "外文"}],
    ),
    (
        "cand-wdhi-0322", "trm-0055", "器物名",
        "埃及家具中用作枕头的木制头靠，有时饰以神明图像。材料将其护佑睡眠者的说法记为当时的信仰解释；王后赫特弗瑞丝的家具碎片中亦见一例。",
        117, [],
    ),
    (
        "cand-wdhi-0338", "trm-0056", "器物名",
        "印度河流域城市特有的小型印模，通常以块滑石或更常见的皂石雕刻。图案多为动物，常见一头类似公牛的动物立于疑似祭坛前，也有人像及大象、犀牛、老虎等；功能未定，或为宗教护身符，或用于辨别商品。",
        154, [],
    ),
    (
        "cand-wdhi-0339", "trm-0057", "概念",
        "印度河流域印章上的标记。材料称其似乎是尚未破译的文字，已确定400到600个字符，主要为象形文字，亦有抽象字符；不写作已证实的书写系统。",
        160, [],
    ),
]

# Extract verbatim quote sentences around the keyword from the source line.
KEYWORDS = {
    "cand-wdhi-0281": "这种独有的染料从海螺中提取而来，被称之为叙利亚紫。",
    "cand-wdhi-0283": "除了船的创造，腓尼基人还在叙利亚北闪米特（North Semitic）字母的基础上发明了一种被认为是首个字母文字系统的音标字母系统。",
    "cand-wdhi-0284": "形式变化后形成了阿拉伯和希伯来字母以及可能的印度婆罗米（Brahmi）字母，而人们对于后者还存在相当大的争议。",
    "cand-wdhi-0322": "木质头靠用作枕头，有时它们装饰着神明图像，以保护睡眠者免受伤害。",
    "cand-wdhi-0338": "对于印度河流域的城市而言，首个独一无二的工艺品是小型印模，它通常用一种被称为块滑石的硬质岩石或更常见的皂石雕刻而成。",
    "cand-wdhi-0339": "许多印章上的标记似乎是尚未破译的文字，迄今为止，仅确定了400到600个字符。",
}


def yaml_scalar(s: str) -> str:
    # All our strings contain Chinese punctuation; use double-quoted JSON style
    # for safety (valid YAML double-quoted scalar).
    return json.dumps(s, ensure_ascii=False)


def build_card(unit_id, label, label_alt, quote, locator, definition, term_kind):
    lines = [f"unit_id: {unit_id}", f"label: {yaml_scalar(label)}"]
    if label_alt:
        lines.append("label_alt:")
        for a in label_alt:
            lines.append(f"- value: {yaml_scalar(a['value'])}")
            lines.append(f"  script: {a['script']}")
            lines.append(f"  kind: {yaml_scalar(a['kind'])}")
    lines.append("provenance:")
    lines.append("- citation: full2/full2.md")
    lines.append(f"  locator: {yaml_scalar(locator)}")
    lines.append(f"  quote: {yaml_scalar(quote)}")
    lines.append("  paraphrase: null")
    lines.append(f"definition: {yaml_scalar(definition)}")
    lines.append(f"term_kind: {yaml_scalar(term_kind)}")
    lines.append("version: 1")
    lines.append("evidence_status: 二次")
    return "\n".join(lines) + "\n"


def main():
    src_lines = SRC.read_text(encoding="utf-8").split("\n")
    rows = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
    by_id = {r["candidate_id"]: r for r in rows}

    # Pre-flight: confirm each candidate is pending+approved-free and type/label.
    for cid, uid, *_ in ITEMS:
        r = by_id[cid]
        assert r["state"] == "pending", (cid, r["state"])
        assert r["payload"]["unit_type"] == "term", (cid, r["payload"]["unit_type"])
        assert (r["payload"]["knowledge_match"] or {}).get("status") == "novel", cid
        out = ROOT / "04-knowledge" / "terms" / f"{uid}.yaml"
        assert not out.exists(), f"target exists: {out}"

    written = []
    for cid, uid, kind, definition, lineno, label_alt in ITEMS:
        r = by_id[cid]
        label = r["payload"]["label"]
        quote = KEYWORDS[cid]
        # Verify the quote is a verbatim substring of the cited source line.
        assert quote in src_lines[lineno - 1], f"quote not verbatim at L{lineno}: {cid}"
        locator = f"行 {lineno}"
        card = build_card(uid, label, label_alt, quote, locator, definition, kind)
        out = ROOT / "04-knowledge" / "terms" / f"{uid}.yaml"
        out.write_text(card, encoding="utf-8", newline="\n")
        written.append((cid, uid))

        r["target_ref"] = f"04-knowledge/terms/{uid}.yaml"
        r["state"] = "applied"
        r["decision"] = {
            "status": "approved",
            "reason": "Q1 通过：源文对该对象有超出名字的实质陈述；字段齐全，按 term 建卡；source_backed_only，未作外部核验。",
            "decided_by": "Agent",
            "decided_at": DATE,
        }
        r["updated_at"] = DATE

    LEDGER.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
        encoding="utf-8", newline="\n",
    )

    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    cc = m["candidate_counts"]
    cc["applied"] += len(written)
    cc["pending"] -= len(written)
    MANIFEST.write_text(
        json.dumps(m, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8", newline="\n",
    )

    print(f"WROTE {len(written)} cards:")
    for cid, uid in written:
        print(f"  {cid} -> {uid}")
    print("candidate_counts:", cc)


if __name__ == "__main__":
    main()
