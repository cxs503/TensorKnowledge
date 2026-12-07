# Tutorial 01: physical experiment and independent learner pilot

**Protocol version:** 0.1.0 · **Prepared:** 2026-11-30 · **Status:** proposed, not executed.

This is a collection and review protocol, not an experiment report or a completed learner study. It accompanies the [tutorial](README.md) and its [invented arithmetic example](ILLUSTRATIVE_ANALYSIS.md). No participant, reviewer, experimental result, or pass decision is asserted here.

## A. Physical run: collect evidence before interpreting it

Use the equipment and safety guidance in tutorial §3. Record a run ID, tutorial commit SHA, date, setup sketch, bob and pivot geometry, instruments and indicated resolution, length measurement procedure, angle-setting method, and any available calibration information. Do not imply calibration when none was performed.

1. Record the prediction and proposed exclusion rules before collecting data.
2. Use the same compact bob, pivot, and nominal small release angle across the four proposed lengths. Measure actual length to the bob's centre of mass, not merely the string length; for an approximately uniform symmetric bob its geometric centre is a practical approximation.
3. Mark a reference near the equilibrium position. Start timing at a crossing in one chosen direction (count zero); stop at the tenth subsequent crossing in that same direction. Record actual cycle count. Restart the bob for each repeat and record the release angle. Keep the swing path clear and stop if the support or bob is insecure.
4. Record at least three attempted runs per length, including failures, in acquisition order. Do not discard a timing merely because it disagrees with the model. Retain the original record even if excluded from a specific calculation.
5. Plot period and squared mean period against actual length, and residuals against length. Keep a free-intercept fit separate from any origin-constrained comparison. Record rounding, formulas, data selection, and analysis version. Discuss the limited number of points and plausible effects of the setup; do not equate a small residual or timing spread with a complete uncertainty budget.
6. Have a second person repeat the procedure or independently reanalyze the raw records. Record which was done; computational reproduction and physical replication are different activities.

### Empty acquisition record (copy into a separate run directory)

| Run ID | Order | Actual L (m) | Release angle (deg) | Direction | Full cycles | Elapsed time (s) | Included? | Incident / exclusion reason |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

Use an explicit missing marker for unavailable fields; never replace missing observations by zero or invented values. Keep source type `physical-observation` only for genuine observations. The original invented CSV remains unchanged. A proposed evidence package contains the raw acquisition file, setup record, analysis, figures or tabular equivalents, and independent check report, each tied to the tutorial and analysis revision. The collection template is not evidence until filled with actual records.

## B. Independent reviews

A qualified physics/measurement reviewer and a learning-design reviewer should each identify the exact revision assessed, their qualifications and independence, materials examined, specific issues, severity, required changes, and disposition. A reviewer must not be the sole author approving their own work. An accessibility walkthrough should check the non-video alternatives, instructions, units, and readability.

| Gate | Required evidence | Status at protocol creation |
|---|---|---|
| Physics and measurement | Signed or attributable independent review, including model assumptions, safety, timing and uncertainty | pending |
| Computational reproducibility | Independent execution with input and output revisions recorded | pending |
| Physical reproducibility | Real raw records and an independent check identifying what was repeated | pending |
| Learning design and accessibility | Independent review of outcome alignment, task clarity and alternatives | pending |
| Learner pilot | Real participant task records, feedback and revisions | pending |

## C. Formative learner pilot (proposed)

Recruit a small voluntary group of adult beginners (a practical initial target is 3–5, not a statistically representative sample). Explain the purpose and consent to data collection; permit withdrawal. Use pseudonymous IDs, collect only task-relevant information, and keep identifiable records outside the public repository. Publish only consented, appropriately de-identified summaries. No recruitment or participation has occurred.

Before opening answers or consulting an agent, ask each learner to classify an observation versus an explanation, write a prediction, and specify one way to test it. Record their initial reasoning. Then ask them to follow §3 or use the explicitly invented dataset if physical equipment is unavailable. Keep the physical and arithmetic-only routes separate in the report. Let them inspect the worked example only after attempting a hand calculation. Finally, give an unfamiliar transfer problem and ask them to critique a deliberately flawed agent report.

For each outcome in tutorial §10, record observable evidence, assistance used, and one of: not assessed, developing, competent, strong. Use the same fixed fictional report in §6 for every learner on this tutorial revision; preserve their unaided answer separately from their post-agent revision. Record physical collection as not assessed on nonphysical routes; score extension design separately from any actual execution and validation. A correct arithmetic-only response is not evidence of physical data collection. Do not infer independent mastery from agent-generated answers. Record time spent, blocked steps, misunderstood terms, and direct feedback with permission. Report actual denominators, missing tasks and disagreements between reviewers; do not invent scores.

Proposed revision trigger: any safety issue, fabricated-source confusion, or inability to distinguish invented from observed data blocks validation; repeated confusion on a task triggers a design revision and a new check. These are project decisions for independent reviewers to approve, not empirically calibrated thresholds.

## D. Release decision

Remain `draft` until actual evidence is recorded. A source check, completed template, or passing automated test is not a professional review or a learner pilot. Record any changes after reviews against the assessed commit, and repeat affected checks. A qualified subject review and actual learner pilot are mandatory before `validated`; other applicable quality gates in [content governance](../../governance/content-quality.md) must also be satisfied.

## References for the protocol

- [OpenStax, University Physics Volume 1, §15.4](https://openstax.org/books/university-physics-volume-1/pages/15-4-pendulums): ideal simple-pendulum model and scope; see tutorial source [1]. The protocol is independently authored.
- [NIST/SEMATECH e-Handbook, §5.6.1.9](https://www.itl.nist.gov/div898/handbook/pri/section6/pri619.htm), accessed 2026-11-30: residual plots as a diagnostic of a fitted model. This source does not validate this pendulum setup.
- [JCGM 200:2012, VIM 2.21](https://jcgm.bipm.org/vim/en/2.21.html) and [4.14](https://jcgm.bipm.org/vim/en/4.14.html), accessed 2026-11-30: repeatability and resolution terminology.
