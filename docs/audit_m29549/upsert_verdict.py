#!/usr/bin/env python3
"""m29549 board-audit: upsert verdict for m15269 KBM-CLEAN-W1 (independent re-verification).

Usage: python3 docs/audit_m29549/upsert_verdict.py
Idempotent: ON CONFLICT (repo, scope, verdict_by) DO UPDATE.
"""
import json
import subprocess

evidence = {
    "impl_files": [
        "ke/clean.py (649 lines, rule engine R01-R05/X01-X07 + 2 adapters + verify()/resummarize())",
        "scripts/cleaning_ab_rules.py",
        "scripts/cleaning_audit_sample.py",
        "tests/test_kbm_clean.py",
        "docs/kbm-clean-w1.md"
    ],
    "entry": "python -m ke.clean {run|verify|resummarize} --scope files|reports (re-verified rc=0 in m29549 worktree)",
    "run_artifacts": [
        "runs/cleaning-w1/knowledge/ledger.jsonl (286 rows at commit 535b295; removed from HEAD by later gate-filter, recoverable via git show 535b295)",
        "runs/cleaning-w1/knowledge/summary.json (items_scanned=286, kept/repaired/excluded=249/35/2, bytes_in=19375759, bytes_out=19374471)",
        "runs/cleaning-w1/reports/ledger.jsonl (9504 rows at 535b295)",
        "runs/cleaning-w1/reports/summary.json (items_scanned=9504, kept/repaired/excluded=7225/1891/388, bytes_in=88717319, bytes_out=87609351)",
        "runs/cleaning-w1/ab_rules_v1_v2.json, sensitivity.json, fig_clean_w1.png, v1-baseline ledgers"
    ],
    "tests": ["tests/test_kbm_clean.py -q -> 14 passed, 1 xfailed (X05 known defect, honestly registered)"],
    "integration_callers": [
        "none in product path: ke/cli.py and ke/api.py do not reference ke.clean; only tests/test_kbm_clean.py imports it -> L3 not reached"
    ],
    "benchmark": "ABSENT: SELECT ... FROM tensor_benchmark_cases WHERE anchor_slug='KBM-CLEAN-W1' -> 0 rows (only KBM-TKC-INDEX-API exists). Report C1-C4 are master-ledger criteria, not benchmark-table criteria -> L4 not machine-adjudicable",
    "repro_cmd": "python -m ke.clean run --scope files --root knowledge --out <dir> (x2) + python -m ke.clean verify --scope files --root knowledge --out <dir>; re-run in m29549: both runs rc=0, identical ledger_sha256=d70a4da9a50eeaab..., verify rc=0 [OK] ledger=346 excluded=2 recomputation-consistent (corpus grew 286->346 since snapshot)",
    "external_anchor": "ISO/IEC 25012:2008, RFC 3629, Unicode UAX #15, gitleaks regex family, OpenRefine dedup paradigm (per report section 1)",
    "report": "tensor_reports id=14366, six sections complete; all table numbers re-checked against committed artifacts at 535b295 with zero deviation",
    "pr": "PR 57 merged, commit 535b29539f6ea5e7fcfa2e39a4d8752d01538e69",
    "level_rationale": "L2: real code input->compute->output, unit-verified, full-corpus artifacts, deterministic recomputation independently re-confirmed. L3 not reached (no product-path callers). L4 not reached (0 benchmark cases registered for anchor).",
    "findings": [
        {"id": "F1", "severity": "material", "note": "tensor_benchmark_cases has 0 rows for anchor_slug='KBM-CLEAN-W1'; benchmark judge (sole arbiter per board order) cannot adjudicate; L4 blocked until cases registered"},
        {"id": "F2", "severity": "material", "note": "reports-scope live re-run not performed (requires DB snapshot); 9504-row ledger verified from committed artifact only"},
        {"id": "F3", "severity": "minor", "note": "original runs/cleaning-w1 artifacts removed from HEAD by later gate-filter commit; recoverable from 535b295"},
        {"id": "F4", "severity": "minor", "note": "knowledge corpus grew 286->346 files since snapshot; determinism still holds on current corpus (identical sha across two fresh runs)"}
    ],
    "prior_verdict": "row id=275 (mission_id=15269, level=2, gate_state=confirmed) pre-existed; this upsert re-verifies independently and agrees at L2"
}

json_str = json.dumps(evidence, ensure_ascii=False).replace("'", "''")
sql = f"""INSERT INTO tensor_maturity_verdicts (repo, scope, mission_id, level, evidence, verdict_by)
VALUES ('TensorKnowledge', 'm15269 KBM-CLEAN-W1', 29549, 2, '{json_str}', 'board-audit')
ON CONFLICT (repo, scope, verdict_by) DO UPDATE SET
  mission_id = EXCLUDED.mission_id,
  level = EXCLUDED.level,
  evidence = EXCLUDED.evidence;"""

p = subprocess.run(["psql", "-U", "postgres", "-d", "tensorplatform", "-v", "ON_ERROR_STOP=1"],
                   input=sql, capture_output=True, text=True)
print("rc:", p.returncode)
print(p.stdout[-800:])
print(p.stderr[-800:])
