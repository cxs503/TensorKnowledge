#!/usr/bin/env python3
"""m29576 board-audit: upsert the maturity verdict for m15269 (KBM-CLEAN-W1).

Idempotent: one row per (repo, scope, verdict_by) -> ON CONFLICT DO UPDATE.
Every value in `evidence` is a pointer to a file/line/artifact/test actually re-checked
by this audit (runs/m29576-audit/audit_result.json, docs/audit_m29576/audit_report.md).
"""
from __future__ import annotations

import json
import subprocess

MISSION = 29576
REPO = "TensorKnowledge"
SCOPE = "m15269 KBM-CLEAN-W1"
LEVEL = 2
BY = "board-audit"

evidence = {
    # ---- 必交八键 ----
    "impl_files": [
        "ke/clean.py:1-649 — rule engine (normalize R01-R05, exclude X01-X07, single primary reason code), "
        "adapters iter_file_items() ke/clean.py:415-438 (files) / fetch_reports() ke/clean.py:440-465 (psql COPY, "
        "WHERE status='published'), verify() ke/clean.py:498-556, resummarize() via summarize() ke/clean.py:371-408, "
        "CLI main() ke/clean.py:571-649",
        "scripts/cleaning_ab_rules.py — v1 vs v2 rule diff (artifact ab_rules_v1_v2.json)",
        "scripts/cleaning_audit_sample.py — stratified sampling audit (reuses the engine's own regex family, see F5)",
        "tests/test_kbm_clean.py — 15 cases (14 passed + 1 xfail registered honestly)",
        "docs/kbm-clean-w1.md — six-section mission report (mirrors tensor_reports id=14366)",
        "audit/m29576/verify_m15269.py — this audit's independent harness (independent re-aggregation, source anchoring, "
        "fault injection, independent precision probe)",
    ],
    "entry": "python -m ke.clean {run|verify|resummarize} --scope files|reports; re-executed in the m29576 worktree: "
             "run --scope files --root knowledge -> rc=0 (two runs, identical ledger_sha256 "
             "d70a4da9a50eeaab...), verify --scope files --root knowledge -> rc=0 '[OK] ledger=346 excluded=2 recomputation-consistent'",
    "run_artifacts": [
        "commit 535b295 (PR #57, merged) runs/cleaning-w1/knowledge/ledger.jsonl — 286 rows; "
        "runs/cleaning-w1/knowledge/summary.json — items_scanned=286, kept/repaired/excluded=249/35/2, "
        "bytes_in=19375759, bytes_out=19374471, ledger_sha256=432f5c1d55ffef67... (recovered via "
        "`git show 535b295:runs/...`; the files were dropped from HEAD by a later gate-filter commit)",
        "commit 535b295 runs/cleaning-w1/reports/ledger.jsonl — 9504 rows; runs/cleaning-w1/reports/summary.json — "
        "items_scanned=9504, kept/repaired/excluded=7225/1891/388, bytes_in=88717319, bytes_out=87609351, "
        "ledger_sha256=22d17ad5b143bcc4...; exclusion_reasons={X02:185, X03:63, X06:140}",
        "commit 535b295 runs/cleaning-w1/ab_rules_v1_v2.json (excluded_a=1813, excluded_b=388, rescued=1444, "
        "rescued_with_unit_evidence=33, rescued_with_eq_evidence=2, newly_excluded=19) and sensitivity.json "
        "(subsample_n=2428, process_knowledge_min 1/2/3 -> X06 11/36/79)",
        "audit artifacts of THIS audit: runs/m29576-audit/audit_result.json (machine-readable results), "
        "runs/m29576-audit/audit_log.txt, runs/m29576-audit/figure_numbers.json, "
        "runs/m29576-audit/fig_audit_m15269.png, docs/audit_m29576/audit_report.md, published report id=26758",
    ],
    "tests": [
        "tests/test_kbm_clean.py -q -> 14 passed, 1 xfailed, rc=0 (re-run in the m29576 worktree; the xfail is the "
        "honestly registered synthetic-corpus X05 defect announced by the mission)",
        "NOT RUN: the repository's full test suite (the mission's own report 14366 section 5 note 6 records 6 "
        "pre-existing failures in test_ke_migrate / test_sediment_ke_relay, 369 vs 257 counter drift, not fixed by "
        "m15269 nor by this audit)",
    ],
    "integration_callers": [
        "NONE in the product path: ke/cli.py, ke/api.py and ke/api.service contain 0 references to ke.clean; the only "
        "importer in the repository is tests/test_kbm_clean.py:14 (plus this audit's own scripts) -> L3 not reached",
        "no platform-side consumer found (the ledger lives under runs/ and is not published as a table/asset)",
    ],
    "benchmark": "ABSENT: SELECT case_name,metric,tolerance FROM tensor_benchmark_cases WHERE anchor_slug='KBM-CLEAN-W1' "
                 "-> 0 rows (only 'w18-armC-clean-tree-false-positives' matches on the word 'clean', a different anchor). "
                 "The board rule 'the benchmark table is the sole arbiter' therefore has no judge for this anchor; the "
                 "mission's C1-C4 are master-ledger (self-declared) criteria, not benchmark-table criteria -> L4 is not "
                 "machine-adjudicable (finding F1).",
    "repro_cmd": "cd <repo> && python3 -m ke.clean run --scope files --root knowledge --out /tmp/r1 && "
                 "python3 -m ke.clean run --scope files --root knowledge --out /tmp/r2 && "
                 "python3 -m ke.clean verify --scope files --root knowledge --out /tmp/r1  # observed: both runs "
                 "ledger_sha256=d70a4da9a50eeaab..., verify rc=0, [OK] ledger=346 excluded=2 (corpus grew 286->346). "
                 "Full independent re-verification incl. the pinned reports-scope replay and 6 fault injections: "
                 "python3 audit/m29576/verify_m15269.py  (observed: reports digest reproduced bit-exactly "
                 "22d17ad5b143bcc4..., 0/9504 rows differ; 9504/9504 rows sha256-anchored to the DB source rows; "
                 "fault injection caught T1/T2/T3/T4(--root)/T4(--pg-expected) and MISSED T3b (self-consistent forgery) "
                 "and T4(reports without --pg-expected)).",
    "external_anchor": [
        "method anchors cited by the mission (report 14366 section 1): ISO/IEC 25012:2008 data-quality model, "
        "RFC 3629 (UTF-8), Unicode UAX #15 (NFC), gitleaks/trufflehog secret-scanning regex family, "
        "OpenRefine key-collision dedup paradigm",
        "measurement anchors used by THIS audit (independent of the mission): DB source rows tensor_reports "
        "(published, id<=14353 -> exactly the 9504 ledger keys, sha256 of every markdown re-derived and equal), "
        "on-disk knowledge/ files (286 rows -> 274 still byte-identical, 12 changed after the snapshot, 0 missing), "
        "platform benchmark table tensor_benchmark_cases (0 rows for this anchor)",
        "delivery identity: PR #57 merged, commit 535b29539f6ea5e7fcfa2e39a4d8752d01538e69, platform report "
        "tensor_reports id=14366 (published, mission_id=15269, six sections present)",
    ],
    # ---- 判级与审计结论 ----
    "level_rationale": "L2 (independent functional implementation): real code, input->computation->output, unit-verified "
                       "(14 passed + 1 xfailed), full-corpus artifacts, and the shipped ledger is reproduced BIT-EXACTLY "
                       "by an independent replay (9504/9504 rows, identical ledger_sha256) plus an independent "
                       "re-aggregation that closes summary.json with 0 mismatches over 17 fields and a byte identity "
                       "that holds. L3 not reached (no product-path caller). L4 not reached (benchmark table has 0 rows "
                       "for this anchor). L5 not reached (no scientific case / error-vs-reference study). A long report "
                       "does not raise the level: the level follows the functional substance.",
    "checks_run": {
        "independent_re_aggregation": "ledger->summary closure recomputed with the auditor's own code (no import of "
                                      "ke.clean.summarize): knowledge 286 rows and reports 9504 rows, 0/17 fields "
                                      "mismatched, byte identity kept+repaired+excluded==bytes_in holds, primary-reason "
                                      "sum == excluded total holds",
        "source_anchoring": "reports: every one of the 9504 ledger rows re-anchored to the DB markdown "
                            "(sha256 + byte count) -> 9504 equal, 0 mismatch, corpus set identical to "
                            "'published AND id<=14353'; knowledge: 274/286 still byte-identical on disk",
        "bit_exact_replay": "subject engine re-run on the pinned corpus -> 0/9504 differing rows, ledger_sha256 "
                             "22d17ad5b143bcc4... identical to the shipped summary",
        "determinism": "files scope run twice -> identical ledger_sha256 d70a4da9a50eeaab..., verify rc=0",
        "fault_injection": "6 injections against ke.clean verify(): T1 tamper summary -> rc=1 caught; T2 tamper ledger "
                           "row -> rc=1 caught; T3 forged row with inconsistent bytes -> rc=1 caught; T3b forged row + "
                           "resummarize (fully self-consistent) -> rc=0 MISSED (verifier has no source anchor); "
                           "T4 dropped row with --root -> rc=1 caught; T4 dropped row on the reports scope without "
                           "--pg-expected -> rc=0 MISSED (coverage equality only closes when the flag is passed)",
        "independent_precision_probe": "second detector family (<num><unit> order, Unicode math symbols, table rows, "
                                       "digit density) over 40 X06 + 40 X02 + 40 X03 + 40 kept + 40 repaired sampled "
                                       "rows: the probe flags 90% of X06 rows but ALSO 100% of kept rows -> the probe "
                                       "is non-discriminative and is therefore NOT used to certify precision; manual "
                                       "reading of the sampled intros shows the excluded items are genuinely "
                                       "orchestration logs / stubs",
        "benchmark_lookup": "tensor_benchmark_cases WHERE anchor_slug='KBM-CLEAN-W1' -> 0 rows",
        "integration_scan": "grep over the whole repository: 0 product-path references to ke.clean",
    },
    "findings": [
        {"id": "F1", "severity": "material", "status": "open",
         "note": "tensor_benchmark_cases has 0 rows for anchor_slug='KBM-CLEAN-W1': the sole-arbiter benchmark judge "
                 "does not exist for this anchor, so L4 cannot be granted and the mission's C1-C4 remain self-declared "
                 "criteria. Remedy: register benchmark cases (case_name/metric/tolerance) for this anchor."},
        {"id": "F2", "severity": "material", "status": "closed-by-this-audit",
         "note": "The previous verdict (id=275) recorded 'reports-scope live re-run not performed'. This audit DID "
                 "replay the reports scope on the pinned corpus (published AND id<=14353): 0/9504 rows differ, "
                 "ledger_sha256 reproduced bit-exactly, 9504/9504 rows sha256-anchored to the DB source. F2 is "
                 "resolved."},
        {"id": "F5", "severity": "material", "status": "open",
         "note": "The mission's C4 'contradiction rate 0/325 = 0.00%' is a SELF-CERTIFYING metric: it counts "
                 "unit/equation evidence with the same regex family (UNITS_RE/EQ_RE) that the X06 guard uses to refuse "
                 "exclusion, so all 140 X06 rows are structurally incapable of carrying that evidence (measured: 0 rows "
                 "with unit_hits>0 and 0 with eq_hits>0). The bundled 'independent' sampler "
                 "scripts/cleaning_audit_sample.py reuses the very same regexes, so it is not independent either. The "
                 "true false-exclusion rate is therefore UNMEASURED (WITHHELD), while the report marks C4 as met. "
                 "Remedy: measure precision with signals that are not used by the decision rule."},
        {"id": "F6", "severity": "material", "status": "open",
         "note": "ke.clean verify() is a self-consistency checker, not a source-anchored checker: a fully self-consistent "
                 "forgery (row bytes/bytes_out/digests edited, summary regenerated) passes with rc=0 (T3b), and on the "
                 "reports scope the coverage equality only closes when --pg-expected is passed (T4 without the flag -> "
                 "rc=0), while the repro command printed in the mission report does not pass it. Remedy: make verify() "
                 "re-derive sha256 from the corpus (DB/file source) instead of trusting the ledger."},
        {"id": "F7", "severity": "minor", "status": "open",
         "note": "The mission title says '9446 published reports', but the DB shows 9499 published at goal creation "
                 "(2026-11-11 21:15:27) and 9514 at report publication (21:32:04); the ledger pins exactly the 9504 "
                 "published reports with id<=14353. The snapshot itself is self-consistent and reproducible, but the "
                 "9446 figure never appears in the report or artifacts (unreconciled count)."},
        {"id": "F8", "severity": "minor", "status": "open",
         "note": "The knowledge corpus grew 286->346 files and 12 of the 286 snapshotted files changed content "
                 "(274/286 still byte-identical), so the shipped knowledge ledger is no longer reproducible as a whole "
                 "from the current tree; only the snapshot_digest-anchored rows still hold."},
        {"id": "F9", "severity": "minor", "status": "open",
         "note": "X02 stub exclusion also removes 'pointer-only' reports (e.g. report:11080 'see "
                 "docs/POWER_LOAD_SYSTEM_MATURITY_P199W1N10.md'), which loses the pointer in the report corpus; the "
                 "knowledge body itself remains in the files corpus."},
    ],
    "report": "tensor_reports id=26758 (published, mission_id=29576) — six-section audit report with the "
              "re-verification tables and fig_audit_m15269.png; audited mission's own report: tensor_reports id=14366 "
              "(six sections, all 20 parsed quantities equal to the shipped artifacts and to this audit's recompute, "
              "max deviation 0)",
    "pr": "PR #57 merged (TensorKnowledge); delivery commit 535b29539f6ea5e7fcfa2e39a4d8752d01538e69",
    "prior_verdict": "row id=275 (mission_id=29549, level=2, gate_state=confirmed) pre-existed from an earlier "
                     "cross-check; this upsert is an independent re-verification and agrees at L2 while closing F2 and "
                     "adding F5/F6/F7/F8/F9.",
    "verdict": "L2 confirmed (gate_state=confirmed, consume the debt). Level is unchanged; the audit closes the "
               "'reports-side not replayed' objection and records three open material items (F1 benchmark absent, F5 "
               "self-certifying precision metric, F6 verifier without source anchor) that must be fixed before any L4 "
               "claim.",
}

sql = f"""INSERT INTO tensor_maturity_verdicts
  (repo, scope, mission_id, level, evidence, verdict_by, gate_state, gate_level, gate_note)
VALUES ('{REPO}', '{SCOPE}', {MISSION}, {LEVEL}, '{json.dumps(evidence, ensure_ascii=False).replace("'", "''")}',
        '{BY}', 'confirmed', {LEVEL},
        '{json.dumps({"why": "Independent re-verification: 9504/9504 ledger rows source-anchored to DB (sha256 equal) and the shipped ledger reproduced bit-exactly on the pinned corpus; 0/17 summary fields mismatched under the auditor's own aggregation; 14 passed + 1 xfailed. L2 confirmed; L3 not reached (no product-path caller), L4 not reached (tensor_benchmark_cases has 0 rows for this anchor). Open material items: F1 benchmark absent, F5 self-certifying precision metric (C4 0/325), F6 verify() without source anchor. Prior F2 (reports-side not replayed) closed by this audit.", "by": BY, "mission_id": MISSION}, ensure_ascii=False).replace("'", "''")}')
ON CONFLICT (repo, scope, verdict_by) DO UPDATE SET
  mission_id = EXCLUDED.mission_id,
  level = EXCLUDED.level,
  evidence = EXCLUDED.evidence,
  gate_state = EXCLUDED.gate_state,
  gate_level = EXCLUDED.gate_level,
  gate_note = EXCLUDED.gate_note;"""

p = subprocess.run(["psql", "-h", "127.0.0.1", "-U", "foundation", "-d", "tensorplatform",
                    "-v", "ON_ERROR_STOP=1"], input=sql, capture_output=True, text=True)
print("rc:", p.returncode)
print(p.stdout[-500:])
print(p.stderr[-500:])
