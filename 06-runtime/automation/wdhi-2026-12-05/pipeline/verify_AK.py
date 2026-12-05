"""Final acceptance for changeset AK (claim / evidence intake)."""
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[4]
B = ROOT / "06-runtime/automation/wdhi-2026-12-05"
PKG = ROOT / "03-processing/2026-margolin-world-design-history-i"
LEDGER = PKG / "candidate-ledger.jsonl"
MANIFEST = PKG / "manifest.json"
SUMMARY = PKG / "summary.md"
REGISTRY = ROOT / "04-knowledge/quality/claim-registry.yml"
LEADLOG = ROOT / "04-knowledge/quality/source-lead-log.jsonl"

SIX = {"factual_claim", "interpretive_claim", "synthetic_claim",
       "evaluative_claim", "contested_claim", "historiographic_claim"}
FORBIDDEN = {"consensus", "confidence", "verification_level", "match_quality",
             "match_score", "verified_fields", "platform", "url"}
ok, bad = [], []


def check(cond, msg):
    (ok if cond else bad).append(msg)


reg = yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))
claims = reg["claims"]
leads = [json.loads(l) for l in LEADLOG.read_text(encoding="utf-8").splitlines() if l.strip()]
rows = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
by_id = {r["candidate_id"]: r for r in rows}
manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

# 1) registry shape
check(reg["claim_count"] == len(claims), "claim_count == len(claims): %d" % len(claims))
check(reg["notice"].startswith("本登记表为源文命题留痕"), "registry notice present")
check(len({c["claim_id"] for c in claims}) == len(claims), "claim_id unique")
check(all(re.fullmatch(r"clm-\d{4}", c["claim_id"]) for c in claims), "claim_id format clm-NNNN")

# 2) claim fields
check(all(c["claim_type"] in SIX for c in claims), "claim_type all in 6-value vocabulary")
check(all(c["evidence_status"] == "source_backed" for c in claims), "evidence_status all source_backed")
check(all(c["statement_en"] is None for c in claims), "statement_en all null")
check(not [k for c in claims for k in FORBIDDEN if k in c], "no forbidden verification fields")
check(all(c["provenance"] and any(p.get("paraphrase") for p in c["provenance"]) for c in claims),
      "every claim has provenance with paraphrase")
check(all(c["source"]["doc_id"] for c in claims), "every claim has source.doc_id")

# 3) statement_zh faithful to ledger
mismatch = [c["candidate_id"] for c in claims
            if by_id.get(c["candidate_id"], {}).get("payload", {}).get("statement_zh") != c["statement_zh"]]
check(not mismatch, "statement_zh matches ledger (mismatches: %d)" % len(mismatch))

# 4) ledger closure
closed = [c["candidate_id"] for c in claims + leads
          if by_id.get(c["candidate_id"], {}).get("state") != "applied"]
check(not closed, "all 411 candidates state=applied (open: %d)" % len(closed))
not_appr = [c["candidate_id"] for c in claims + leads
            if (by_id.get(c["candidate_id"], {}).get("decision") or {}).get("status") != "approved"]
check(not not_appr, "all 411 decisions approved (missing: %d)" % len(not_appr))

# 5) lead log
check(len({l["lead_id"] for l in leads}) == len(leads), "lead_id unique: %d" % len(leads))
check(all(l["notice"] == "源文出处线索留痕，非 verify 证据包；未跑外部核验。" for l in leads), "lead notice fixed")
check(all(l["kind"] in {"bibliographic_hint", "source_claim", "basic_fact"} for l in leads), "lead_kind valid")
check(not [k for l in leads for k in FORBIDDEN if k in l], "leads carry no verification fields")

# 6) counters
counts = Counter(r["state"] for r in rows)
mc = manifest["candidate_counts"]
check(all(mc.get(k, 0) == counts.get(k, 0) for k in
          ["pending", "applied", "blocked", "deferred", "duplicate_skipped"]), "manifest counts == ledger")
sm = SUMMARY.read_text(encoding="utf-8")
m = re.search(r"累计\s*\d+\s*候选[:：]\s*pending (\d+)、duplicate_skipped (\d+)、deferred (\d+)、blocked (\d+)、applied (\d+)", sm)
check(bool(m), "summary.md counter line present")
if m:
    vals = [int(x) for x in m.groups()]
    expect = [counts.get(k, 0) for k in ["pending", "duplicate_skipped", "deferred", "blocked", "applied"]]
    check(vals == expect, "summary.md numbers == ledger %s" % expect)

# 7) contract changes landed
check("changeset AK" in (ROOT / ".agents/guards/apply-gates.md").read_text(encoding="utf-8"),
      "apply-gates.md C1 note present")
cg = (ROOT / ".agents/skills/05-quality/lint/references/claim-evidence-governance.md").read_text(encoding="utf-8")
check("intake · source_backed_only" in cg, "governance C2 clause present")
check("B1b 正式条文" in cg, "governance C3 clause present")
check("changeset AK" in (ROOT / "01-domain/taxonomy-registry.md").read_text(encoding="utf-8"),
      "taxonomy-registry C3 note present")
check((ROOT / ".agents/skills/01-intake/ingest/references/claim-registry-schema.md").exists(),
      "claim-registry-schema.md present")

# 8) gates
r1 = subprocess.run([sys.executable, "scripts/validate_body_template.py"], capture_output=True, text=True, cwd=str(ROOT))
fails = [l for l in r1.stdout.splitlines() if l.startswith("FAIL")]
r2 = subprocess.run([sys.executable, "scripts/validate_processing_package.py", str(PKG.relative_to(ROOT))],
                    capture_output=True, text=True, cwd=str(ROOT))
res = next((l for l in r2.stdout.splitlines() if l.startswith("RESULT")), "")
r3 = subprocess.run([sys.executable, "scripts/build_graph.py"], capture_output=True, text=True, cwd=str(ROOT))
graph = r3.stdout.splitlines()[0] if r3.stdout else ""
check(not fails, "body gate FAIL=0")
check(res.startswith("RESULT: PASS"), "processing gate PASS")
check("边 14 条" in graph, "graph edges unchanged (14)")

print("=== AK acceptance: %d OK / %d FAIL ===" % (len(ok), len(bad)))
for x in ok:
    print("  OK  ", x)
for x in bad:
    print("  FAIL", x)
print()
print("claim_type:", dict(Counter(c["claim_type"] for c in claims)))
print("lead_kind :", dict(Counter(l["kind"] for l in leads)))
print("ledger    :", dict(counts))
print("graph     :", graph)
sys.exit(1 if bad else 0)
