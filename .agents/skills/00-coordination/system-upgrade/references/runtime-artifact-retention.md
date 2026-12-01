# Runtime artifact retention policy

Historical files under `06-runtime/automation/` remain in place by default. Size, age and duplication signals are not deletion authority; but when the user explicitly asks to converge the current system, batch scripts, duplicate specifications and stale snapshots that are saved by Git and could be mistaken for current entry points may be removed.

## Retention tiers

- `R1`: evidence, review / defer decisions, manifests, plans, apply reports, inventories, summaries, and other irreplaceable provenance. Preserve data and decisions; batch-local executable code is not required for R1 retention. A filename containing `inventory` or `summary` alone does not prove rebuildability.
- `R2`: mechanically rebuildable projections. A provenance manifest must record the generator identity / hash, invocation or parameters, effective inputs with digests, relevant KU-state digest, and output hashes. Support both the current `outputs[]` and compatible `output_hashes` forms, but an output is R2 only when the manifest lists it exactly and its hash matches. Missing fields, unlisted outputs or hash mismatches mean it stays R1 and, when a narrow generated-state signal is present, is marked `review_required`.
- `R3`: `.bak`, `.tmp`, `.temp`, `.pyc`, `__pycache__/`, `.DS_Store`, and `*.egg-info/`. Clean before task closeout; if temporary retention is needed, keep them in a controlled temp directory.

Unknown artifacts default to R1. Deletion requires an explicit path scope; Git recoverability does not replace deletion authorization, but serves as the recovery boundary for authorized cleanup.

## Workflow

```text
read-only retention report
-> classify R1/R2/R3
-> verify R2 provenance
-> retain in place unless explicit path-level archive or deletion authority exists
```

Run `python scripts/build_runtime_index.py --retention-report`（Step 3 落地）. The report must remain read-only and expose tier counts, R2 provenance gaps, duplicate capacity signals, and R3 residue.

Repository-level generated projections use `06-runtime/state/generated-projections-manifest.json`. It is generated only after all projections have been refreshed.
