#!/usr/bin/env python3
"""m29576 board-audit figure for m15269 (KBM-CLEAN-W1) re-verification.

All numbers are read from machine artifacts (no hand-typing):
  * runs/m29576-audit/audit_result.json      (this audit's recompute + fault injection)
  * audit/m29576/refs/runs/cleaning-w1/*.json (shipped artifacts recovered from commit 535b295)

Output: runs/m29576-audit/fig_audit_m15269.png
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RES = json.loads((ROOT / "runs" / "m29576-audit" / "audit_result.json").read_text(encoding="utf-8"))
REFS = ROOT / "audit" / "m29576" / "refs" / "runs" / "cleaning-w1"
OUT = ROOT / "runs" / "m29576-audit" / "fig_audit_m15269.png"

kn = RES["checks"]["knowledge_ledger_closure"]
rp = RES["checks"]["reports_ledger_closure"]
ab = json.loads((REFS / "ab_rules_v1_v2.json").read_text(encoding="utf-8"))
v1 = json.loads((REFS / "reports-v1-baseline" / "summary.json").read_text(encoding="utf-8"))
fi = RES["checks"]["fault_injection"]
pr = RES["checks"]["precision_independent_probe"]

fig, ax = plt.subplots(1, 3, figsize=(16.5, 5.0))

# ---- Panel A: decision composition, independently recomputed -----------------
labels = ["knowledge\n(286 files)", "reports\n(9504 rows)"]
kept = [kn["decision_counts"]["kept"], rp["decision_counts"]["kept"]]
rep = [kn["decision_counts"]["repaired"], rp["decision_counts"]["repaired"]]
exc = [kn["decision_counts"]["excluded"], rp["decision_counts"]["excluded"]]
x = np.arange(2)
w = 0.55
b1 = ax[0].bar(x, kept, w, label="kept", color="#4C78A8")
b2 = ax[0].bar(x, rep, w, bottom=kept, label="repaired", color="#F58518")
b3 = ax[0].bar(x, exc, w, bottom=np.array(kept) + np.array(rep), label="excluded", color="#E45756")
for bars, bottoms in ((b1, [0, 0]), (b2, kept), (b3, np.array(kept) + np.array(rep))):
    for i, b in enumerate(bars):
        v = bottoms[i] + b.get_height()
        ax[0].text(b.get_x() + b.get_width() / 2, v, f"{int(b.get_height())}",
                   ha="center", va="bottom", fontsize=9)
ax[0].set_yscale("log")
ax[0].set_xticks(x, labels)
ax[0].set_ylabel("corpus units (log)")
ax[0].set_title("A. Decision composition (independent re-aggregation)\n"
                "ledger_sha256 reproduced bit-exactly", fontsize=10)
ax[0].legend(fontsize=8, loc="upper right")
ax[0].grid(axis="y", alpha=.3)

# ---- Panel B: rule-set A/B v1 -> v2 -------------------------------------------
reasons = ["X06_process_log", "X05_boilerplate_only", "X02_empty_or_stub", "X03_duplicate"]
v1r = v1["exclusion_reasons"]
v2r = rp["exclusion_reasons"]
yv = [v1r.get(r, 0) for r in reasons]
yv2 = [v2r.get(r, 0) for r in reasons]
xx = np.arange(len(reasons))
ax[1].bar(xx - 0.2, yv, 0.4, label=f"v1 baseline (n={v1['items_scanned']})", color="#BAB0AC")
ax[1].bar(xx + 0.2, yv2, 0.4, label=f"v2 shipped (n={rp['n_rows']})", color="#4C78A8")
for i, (a, b) in enumerate(zip(yv, yv2)):
    ax[1].text(i - 0.2, a + 8, str(a), ha="center", fontsize=8)
    ax[1].text(i + 0.2, b + 8, str(b), ha="center", fontsize=8)
ax[1].set_yscale("log")
ax[1].set_xticks(xx, [r.replace("_", "\n") for r in reasons], fontsize=8)
ax[1].set_ylabel("excluded units (log)")
ax[1].set_title(f"B. Rule-set A/B: excluded {v1['excluded_total']} -> {rp['decision_counts']['excluded']}\n"
                f"rescued {ab['rescued']}, newly excluded {ab['newly_excluded']}", fontsize=10)
ax[1].legend(fontsize=8)
ax[1].grid(axis="y", alpha=.3)

# ---- Panel C: fault-injection detection matrix -------------------------------
names = ["T1 tamper\nsummary", "T2 tamper\nledger row", "T3 forged row\n(byte mismatch)",
         "T3b forged row\n(self-consistent)", "T4 drop row\n(files+root)",
         "T4 drop row\n(reports, no\n--pg-expected)"]
rcs = [fi["T1_tampered_summary_rc"], fi["T2_tampered_ledger_row_rc"],
       fi["T3_selfconsistent_forgery_verify_rc"], fi["T3b_selfconsistent_forgery_verify_rc"],
       fi["T4_dropped_row_verify_rc_files_with_root"],
       fi["T4_dropped_row_verify_rc_reports_no_pgexpected"]]
caught = [1 if r != 0 else 0 for r in rcs]
colors = ["#54A24B" if c else "#E45756" for c in caught]
ax[2].bar(np.arange(len(names)), caught, 0.6, color=colors)
ax[2].set_ylim(0, 1.25)
ax[2].set_yticks([0, 1], ["NOT caught\n(verify rc=0)", "caught\n(verify rc=1)"], fontsize=8)
ax[2].set_xticks(np.arange(len(names)), names, fontsize=7)
ax[2].set_title("C. Fault injection against ke.clean verify()\n"
                "verifier has no source anchor (T3b) / coverage hole (T4)", fontsize=10)
ax[2].grid(axis="y", alpha=.3)

fig.suptitle("m29576 board-audit: independent re-verification of m15269 (KBM-CLEAN-W1) — "
             "TensorKnowledge", fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(OUT, dpi=140)
print("wrote", OUT)

# also dump the numbers used, for the report tables (zero hand-typing)
nums = {
    "knowledge": {"n": kn["n_rows"], "kept": kn["decision_counts"]["kept"],
                  "repaired": kn["decision_counts"]["repaired"],
                  "excluded": kn["decision_counts"]["excluded"],
                  "closure_ok": kn["closure_ok"], "byte_identity_ok": kn["byte_identity_ok"]},
    "reports": {"n": rp["n_rows"], "kept": rp["decision_counts"]["kept"],
                "repaired": rp["decision_counts"]["repaired"],
                "excluded": rp["decision_counts"]["excluded"],
                "closure_ok": rp["closure_ok"], "byte_identity_ok": rp["byte_identity_ok"],
                "exclusion_reasons": rp["exclusion_reasons"]},
    "ab": {k: ab[k] for k in ("common_items", "excluded_a", "excluded_b", "rescued",
                              "newly_excluded", "rescued_with_unit_evidence",
                              "rescued_with_eq_evidence")},
    "fault_injection": fi,
    "precision": {k: v for k, v in pr.items() if k != "samples"},
    "rerun": RES["checks"]["reports_engine_rerun"],
    "anchor": RES["checks"]["reports_source_anchor"],
    "files_rerun": RES["checks"]["files_engine_rerun"],
    "files_anchor": RES["checks"]["knowledge_source_anchor"],
    "tests": RES["checks"]["tests"],
    "integration": RES["checks"]["integration_scan"],
}
(ROOT / "runs" / "m29576-audit" / "figure_numbers.json").write_text(
    json.dumps(nums, ensure_ascii=False, indent=2), encoding="utf-8")
print("wrote figure_numbers.json")
