#!/usr/bin/env python3
"""m29105 board-audit: insert maturity verdict for m19521 KPI-KB-VERIFY-RATE."""
import json
import psycopg2

evidence = {
    "impl_files": "tools/kpi_kb_verify_rate/{spec,backend,collect,compute,oracle,report,cli,bench}.py (on main, merged via PR #390 / f7d69ec); real code: spec(26 read-only SQL) -> backend(read-only guard) -> collect -> compute(pure fn) -> oracle(independent 2nd path) -> report/cli/bench",
    "entry": "python -m tools.kpi_kb_verify_rate (tools/kpi_kb_verify_rate/__main__.py + cli.py); subcommands collect/measure/report/verify/bench/selftest; re-run 2026-12-02 OK",
    "run_artifacts": "runs/kpi_kb_verify_rate/{result.json,snapshot.json,KPI-KB-VERIFY-RATE.md(7 sections),figures/fig1-3.png,data/*.tsv,figures_manifest.json} on commit 4a45634 (branch agent/m19250, NOT merged to main); committed result.json bound to snapshot_sha256=348c9e05c8f2fa2769b9bdc06206938dcbd04cbda41c1662b6e3f09db67d64d6 (collected 2026-11-13T21:08:43Z), current=0.0 0/5338 NOT_CALIBRATED",
    "tests": "tests/test_kpi_kb_verify_rate.py (26 tests: 25 passed + 1 skipped, re-run 2026-12-02); OVERCLAIM: result cites tests/test_kpi_kb_verify_rate_integration.py (11 tests) which is NOT in committed code (main nor 4a45634)",
    "integration_callers": ".github/workflows/kpi-kb-verify-rate.yml (CI on main, real L3 caller: selftest+pytest+bench on push/PR); OVERCLAIM: result cites ke/kpi_api.py (KE /kpi/kb-verify-rate route) and scripts/kpi_meter_cycle.py (cycle script) - NEITHER present in committed code (main nor 4a45634)",
    "benchmark": "benchmarks/kpi_kb_verify_rate/{cases.json,bench_results.json,bench_table.md} (on main); 3 tiers (A definition-semantics / B scratch-DB live-SQL / C live-DB dual-path) x 3 cases, ref==got exact (tolerance 0), abs_error=0, all pass; re-run 2026-12-02 all_run_checks_pass=true, Tier C 0/5338==0/5338; GAP: tensor_benchmark_cases has 0 rows for anchor_slug='KPI-KB-VERIFY-RATE' (platform referee table not populated; mission self-flagged GAP-KPI-BENCH-REFEREE)",
    "repro_cmd": "python -m tools.kpi_kb_verify_rate collect --out S && python -m tools.kpi_kb_verify_rate measure --snapshot S && python -m tools.kpi_kb_verify_rate verify --snapshot S && python -m tools.kpi_kb_verify_rate bench --snapshot S; re-run 2026-12-02: current=0.0 (0/5338), target=null NOT_CALIBRATED, all_run_checks_pass=true (independent recomputation matches mission claim)",
    "external_anchor": "feature_ledger#164 KPI-KB-VERIFY-RATE; tensor_reports#17750 (published: title/summary/3 figures; markdown body empty - 7-section report only in repo at runs/kpi_kb_verify_rate/KPI-KB-VERIFY-RATE.md on 4a45634)",
    "audit_notes": "Fingerprint mismatch: published report/mission-result cite snapshot_sha256=8d771626.../result_sha256=dc48872d... but committed artifacts bound to 348c9e05... (earlier 21:08:43Z collection); final cycle artifacts runs/kpi_kb_verify_rate/cycles/20261113T230804Z/ never committed. Headline numbers identical across all runs (0/5338=0.00%). Delivery commit 4a45634 NOT merged to main (only on agent/m19250).",
    "key_numbers": {
        "current": 0.0,
        "numerator": 0,
        "denominator": 5338,
        "target": None,
        "target_status": "NOT_CALIBRATED",
        "independent_recompute_2026_12_02": "0/5338=0.0 exact match; bench 3 tiers all pass; pytest 25 passed 1 skipped"
    }
}

sql = """
INSERT INTO tensor_maturity_verdicts (repo, scope, mission_id, level, evidence, verdict_by)
VALUES (%s, %s, %s, %s, %s, %s)
RETURNING id, repo, scope, mission_id, level, verdict_by, gate_state, created_at
"""
conn = psycopg2.connect(dbname="tensorplatform", user="postgres", host="127.0.0.1")
conn.autocommit = True
with conn.cursor() as cur:
    cur.execute(sql, ("TensorKnowledge", "m19521 KPI-KB-VERIFY-RATE", 29105, 4,
                      json.dumps(evidence, ensure_ascii=False), "board-audit"))
    row = cur.fetchone()
    cols = [d[0] for d in cur.description]
    print(json.dumps(dict(zip(cols, [str(v) for v in row])), ensure_ascii=False, indent=1))
conn.close()
print("INSERT OK")
