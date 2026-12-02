#!/usr/bin/env python3
"""Insert verdict for m29446 audit of m15269."""
import json
import subprocess
import sys

evidence = {
    "repo": "TensorKnowledge",
    "entry": "ke/clean.py __main__ -> python -m ke.clean {run|verify|resummarize} (verified rc=0)",
    "scope": "m15269 KBM-CLEAN-W1",
    "tests": ["tests/test_kbm_clean.py -q -> 14 passed, 1 xfailed"],
    "impl_files": [
        "ke/clean.py (34236 B, rule engine R01-R05/X01-X07 + 2 adapters + verify()/resummarize())",
        "scripts/cleaning_ab_rules.py",
        "scripts/cleaning_audit_sample.py",
        "docs/kbm-clean-w1.md"
    ],
    "run_artifacts": [
        "runs/cleaning-w1/knowledge/ledger.jsonl (346 rows, independently reproducible)",
        "runs/cleaning-w1/knowledge/summary.json",
        "runs/cleaning-w1/knowledge/report.md"
    ],
    "benchmark": "absent: tensor_benchmark_cases(anchor_slug='KBM-CLEAN-W1') = 0 rows",
    "integration_callers": [
        "No product path callers: ke/cli.py does not register clean, ke/api.py does not reference it",
        "Only tests/test_kbm_clean.py imports clean"
    ],
    "repro_cmd": "python -m ke.clean run --scope files --root knowledge --out <dir> (two runs produce identical ledger_sha256); python -m ke.clean verify --scope files --out <dir> -> rc=0",
    "level_rationale": "L2: real code + real input (346 files) + recomputable ledger + unit tests + independent recomputation consistent. L3 not reached: not integrated into ke/cli.py or ke/api.py. L4 not reached: 0 benchmark cases for KBM-CLEAN-W1.",
    "findings": [
        {"id": "F1", "title": "knowledge corpus grew from 286 to 346 files (60 new since original snapshot)", "severity": "minor"},
        {"id": "F2", "title": "reports face requires DB access, not locally reproducible", "severity": "material"},
        {"id": "F3", "title": "No tensor_benchmark_cases registered for KBM-CLEAN-W1", "severity": "material"}
    ]
}

# Use psql with stdin to avoid quote escaping issues
sql = f"""INSERT INTO tensor_maturity_verdicts (repo, scope, mission_id, level, evidence, verdict_by)
VALUES ('TensorKnowledge', 'm15269 KBM-CLEAN-W1', 29446, 2, %s, 'board-audit');"""

proc = subprocess.run(
    ["psql", "-U", "foundation", "-d", "tensorplatform"],
    input=sql,
    capture_output=True, text=True
)

# Try with psql -c and escaped JSON
json_str = json.dumps(evidence, ensure_ascii=False)
# Escape single quotes for SQL
json_escaped = json_str.replace("'", "''")
sql2 = f"""INSERT INTO tensor_maturity_verdicts (repo, scope, mission_id, level, evidence, verdict_by)
VALUES ('TensorKnowledge', 'm15269 KBM-CLEAN-W1', 29446, 2, '{json_escaped}', 'board-audit');"""

proc2 = subprocess.run(
    ["psql", "-U", "foundation", "-d", "tensorplatform", "-c", sql2],
    capture_output=True, text=True
)

if proc2.returncode == 0:
    print("Verdict inserted successfully")
    print(proc2.stdout)
else:
    print("ERROR:", proc2.stderr, file=sys.stderr)
    sys.exit(1)
