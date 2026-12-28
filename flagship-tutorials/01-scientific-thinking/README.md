# Scientific Thinking: From Observation to Explanation

**Status:** draft  
**Version:** 0.2.7  
**Audience:** curious learners; no specialist science background required  
**Estimated time:** 3–5 hours, plus optional follow-up investigation  
**Domains:** Cognitive Foundations; Evidence and Reality; Models and Principles; Creativity and Discovery  
**Central question:** How do we move from noticing a phenomenon to a defensible explanation—and then use that explanation to discover something new?

> A scientific explanation is not a confident story. It is a model constrained by evidence, explicit assumptions, and tests that could prove it wrong.

## 1. What you will learn

By the end, you should be able to:

1. distinguish an observation from an interpretation, hypothesis, model, and conclusion;
2. turn a broad curiosity into a precise, investigable question;
3. define variables and design a fair, repeatable test;
4. collect and inspect data, including uncertainty and possible sources of error;
5. construct a simple mathematical model and state its assumptions;
6. compare predictions with observations without hiding inconvenient results;
7. use an AI agent as a research assistant while independently checking its work;
8. transfer the process to a new question and explain what remains unknown.

You do not need to memorize every scientific fact. You do need enough foundational knowledge to recognize what a claim means, what evidence would support it, and where an explanation may fail.

**Prerequisites:** basic arithmetic, square roots, reading a simple graph, and familiarity with seconds and metres. A spreadsheet or paper calculation can replace Python; physical equipment is needed only for the measurement route.

**Concept map:** observation → question → hypothesis → test design → measurement → evidence → model comparison → revision → new question. Uncertainty qualifies measurement and inference at every stage. The arrows are a learning guide, not a universal sequence.

## 2. The inquiry cycle

Scientific work is not always linear. Researchers revisit earlier steps when new evidence exposes a weak assumption or a better question.

1. **Notice:** describe a phenomenon without prematurely explaining it.
2. **Question:** identify something specific that could be investigated.
3. **Operationalize:** define what will be changed, measured, and held constant.
4. **Hypothesize:** state a provisional explanation and a prediction.
5. **Design:** choose a test that can distinguish between plausible explanations.
6. **Observe:** collect data with enough context to interpret it.
7. **Analyze:** compare observations with predictions and quantify uncertainty where possible.
8. **Revise:** retain, narrow, or reject the explanation in light of the evidence.
9. **Communicate:** show the evidence, method, limitations, and reasoning.
10. **Create:** use the improved understanding to ask a new question or build something.

This is a reasoning framework, not a universal recipe. Historical sciences, observational astronomy, field ecology, and controlled laboratory experiments have different methods and constraints.

## 3. Case study: what determines a pendulum's period?

A pendulum is a useful first investigation because it is inexpensive, observable, and connected to a mathematical model.

### 3.1 Start with observation

Hang a small weight from a string and pull it slightly to one side. Release it without pushing. It swings repeatedly.

Write only what you can observe:

- The motion repeats.
- The time for one complete cycle appears fairly consistent.
- Changing the string length seems to change the timing.

Now separate interpretation from observation. "The longer string causes a longer period" is a hypothesis based on an observation, not the observation itself.

### 3.2 Form a precise question

A useful question is:

**How does the pendulum length affect the time for one complete oscillation when the release angle is small?**

This question identifies:
- independent variable: pendulum length, measured from the pivot to the center of the bob;
- dependent variable: period, the time for one complete back-and-forth cycle;
- controlled conditions: bob, pivot, release angle, release method, and measurement procedure.

A fair test changes the intended independent variable while keeping other relevant conditions as stable as practical.

### 3.3 State a hypothesis and prediction

Hypothesis:

> For small release angles, increasing the pendulum length increases its period.

A stronger hypothesis makes a quantitative prediction. The ideal simple-pendulum model predicts:

T = 2π√(L/g)

where:
- T is the period in seconds;
- L is the length in metres, measured from pivot to bob centre;
- g is the local acceleration due to gravity. For rough classroom calculations, use approximately 9.81 m/s²; this rounds the conventional standard-gravity value 9.80665 m/s², which is not the measured value at every location [3].

The equation predicts that period is proportional to the square root of length. If length is multiplied by four, the predicted period doubles.

This is a model, not a law that applies under every condition. It assumes a point-like bob, a light inextensible string, negligible friction and air resistance, and a sufficiently small swing angle for the small-angle approximation. OpenStax derives this result from the small-angle approximation and describes the point-mass, light-string idealization; it notes that sin θ and θ differ by less than 1% for angles below about 15° [1]. The suggested 5–10° release range is a conservative introductory setting, not a high-precision gravimetry setting. In its worked gravimetry example, OpenStax says the maximum angle should be below about 0.5° for the small-angle approximation error to be smaller than the stated precision of the length and period measurements [1].

### 3.4 Design the experiment

**Equipment**
- string and a small, compact weight;
- a secure pivot;
- ruler or measuring tape;
- stopwatch or phone timer;
- notebook or spreadsheet.

**Procedure**
1. Secure the pivot so it does not move.
2. Measure length from the pivot to the centre of the weight.
3. Use a small release angle, for example about 5–10 degrees.
4. Release without pushing.
5. Start timing at a crossing of a reference mark near equilibrium, count that crossing as zero, and stop at the tenth subsequent crossing in the same direction. Opposite-direction crossings are not full cycles.
6. Divide the elapsed time by the actual number of full cycles counted (10 for a completed planned timing). If a missed count cannot be reconstructed, retain the attempted timing and mark it excluded with the reason.
7. Plan at least three attempts per length, for example 0.25 m, 0.40 m, 0.55 m, and 0.70 m. When feasible, shuffle the order of the four lengths separately for each round and record that planned order.
8. Record actual acquisition order and any deviations. If you instead collect all readings in increasing length order, a change over time may be difficult to distinguish from a length effect [7]. See the pilot protocol for the proposed three-block design.
9. Record unexpected events, such as a collision, a moving pivot, or a missed count.

Timing multiple oscillations reduces the relative effect of stopwatch reaction time when the start/stop delay is small compared with the total timing interval. Repetition helps reveal variability; it does not automatically remove a consistent bias.

**Record enough detail for someone else to repeat the activity.** Alongside the table, record:
- bob shape, approximate size and material; string material; and how the pivot is secured;
- how length is measured (pivot to bob centre), and the ruler's smallest displayed increment;
- how the release angle is set, how the bob is released without a push, and the point/direction used to start and stop timing;
- timer type or app, displayed resolution, number of cycles per timing, and number of repeats;
- every raw trial time, actual full-cycle count, target length, actual measured length, block and acquisition order, any excluded trial and the reason for exclusion;
- formulas, rounding, graph axes and units, fitting method, and whether the fitted intercept was free or fixed;
- whether values are learner measurements, external observations (cite the dataset and its origin), simulation outputs, or invented illustrative values. Record the origin of each input separately.

Keep raw observations separate from calculated periods and fitted results. Do not silently delete inconvenient trials. Use the [physical-run and learner-pilot protocol](PILOT_PROTOCOL.md) for a blank acquisition record, independent-review requirements, and a proposed formative pilot. It has not yet been executed.

**Safety:** keep the weight small, secure the pivot, keep faces and fragile objects out of the swing path, and do not use an overhead fixture that may detach.

### 3.5 Record data transparently

Use a table like this only as a summary when each included timing covers ten full cycles and the actual lengths within each target group are sufficiently close under a predeclared tolerance. Retain the per-attempt raw records in the [acquisition template](acquisition-template.csv) and distinguish the target lengths below from the measured lengths. Do not fill missing measurements with guesses.

| Target length (m) | Trial 1: 10 cycles (s) | Trial 2 (s) | Trial 3 (s) | Mean period (s) |
|---:|---:|---:|---:|---:|
| 0.25 | | | | |
| 0.40 | | | | |
| 0.55 | | | | |
| 0.70 | | | | |

Calculate each included trial's period by dividing elapsed time by its actual full-cycle count. Average these periods within the planned target group, and report the included count, mean actual length, and measured-length range. Do not replace actual lengths with target values or include failed counts as valid trials. If actual lengths differ too much for grouping, retain individual pairs and use an alternative analysis after review; see the pilot protocol.

If you cannot perform the experiment, use a traceable external dataset, clearly labeled simulation output, or the invented arithmetic example in §4. Preserve the original source classification. Only real observations can support an empirical conclusion; the alternative route does not establish your own physical measurement competence.

### 3.6 Analyze before explaining

For the grouped introductory analysis, make a scatter plot of mean period T against mean actual length L. Then plot the square of each mean period against the corresponding mean actual length. Record missing groups and unequal repeat counts. The proposed free-intercept fit uses at least three distinct usable groups; if fewer remain, report insufficient data for this exercise. See the pilot protocol for the grouping assumptions and the distinction between grouped and trial-level diagnostics.

The model predicts:

T² = (4π²/g)L

So a plot of T² against L should be approximately a straight line through the origin under ideal conditions. Its slope is 4π²/g, allowing an estimate of g:

g = 4π² / slope

The slope has units s²/m, so the resulting estimate of g has units m/s². Record the regression method and whether an intercept was fitted; these choices affect the interpretation.

Before interpreting the slope, check:
- Are units consistent?
- Is length measured to the bob's centre?
- Is the swing angle small?
- Are repeated trials reasonably consistent?
- Are there outliers with documented causes?
- Does the fitted line show a systematic pattern in its residuals against length?
- For real data, do trial-level residuals change with acquisition order? Use the procedure in the pilot protocol and note that a monotonically ordered length schedule can confound time drift and length effects [7]. A plot without an obvious pattern does not establish absence of drift.

Do not force a line through the origin simply because the ideal equation predicts it. First inspect whether the intercept is consistent with measurement uncertainty and the experimental setup.

### 3.7 Interpret the result

A responsible conclusion has four parts:

1. **Finding:** what pattern does the data support?
2. **Evidence:** which measurements or plots support that statement?
3. **Model comparison:** how well does the prediction agree with the observations?
4. **Limitations:** what could explain disagreement, and what has not been tested?

Avoid saying "the experiment proves the formula." A finite experiment can support a model within tested conditions; it cannot establish that the model is universally true.

## 4. From data to knowledge: a worked reasoning example

### 4.1 Reproduce an illustrative calculation

Work through the [invented pendulum dataset and analysis](ILLUSTRATIVE_ANALYSIS.md), its [CSV input](illustrative-pendulum.csv), and its [Python standard-library analysis script](analyze_illustrative_pendulum.py). The twelve timing values were invented for teaching arithmetic. **They are not experimental measurements or a validated physical simulation.** Reproducing their regression does not verify pendulum physics or measure local gravity.

Calculate the period means, squared periods, ordinary-least-squares line with a free intercept, and residuals; check at least one result by hand before running the script. Explain why a slope-to-gravity conversion is only formal when the input observations were invented. For the actual investigation in §3, replace the *method*, not the provenance: record genuine raw trials separately and never relabel these illustrative values as measured data.

### 4.2 Evaluate evidence and alternative explanations

Suppose a learner finds that a longer pendulum generally has a longer period. That observation is consistent with the model, but it does not by itself establish the square-root relationship.

The learner then plots T² against L. If the points approximately follow a straight line, the result is more specifically consistent with the model's prediction.

Even then, alternative explanations and measurement problems remain possible. For example:
- the length may have been measured to the bottom of the bob rather than its centre;
- the release angle may have varied with length;
- the pivot may have moved;
- the timing method may have introduced a consistent delay;
- air resistance and pivot friction may have affected the motion.

A useful scientific habit is to ask: **What result would make me change my mind?** If every possible outcome is interpreted as support, the hypothesis has not been tested meaningfully.

## 5. Uncertainty and honest measurement

Measurements are not exact. A ruler has finite resolution; a stopwatch depends on reaction time; the bob may not follow an ideal path.

Distinguish:
- **resolution:** the smallest change in the measured quantity that produces a discernible change in the instrument indication; the smallest distinguishable displayed increment is display resolution, not necessarily the resolution of the full measurement system [5];
- **repeatability:** measurement precision under specified repeatability conditions [6];
- **random effect:** a source of trial-to-trial variation under similar conditions;
- **systematic effect:** a consistent influence that may bias results, such as measuring from the wrong reference point;
- **model limitation:** the idealized equation omits effects present in the real setup.

Do not treat *measurement error* and *measurement uncertainty* as synonyms. The International Vocabulary of Metrology (VIM) defines measurement uncertainty as a non-negative parameter characterizing the dispersion of quantity values attributed to a measurand, based on the information used [4]. NIST TN 1297 explains that uncertainty components are grouped by how they are evaluated (Type A by statistical methods, Type B by other means), and that these categories do not map one-to-one onto the commonly used random/systematic labels [2]. This tutorial uses the terms qualitatively and does not claim a complete uncertainty budget.

Do not report more decimal places than the method supports. If the three trials differ noticeably, report the spread as well as the mean. If a systematic effect is suspected, explain how it might shift the result; taking more trials alone may not fix it.

## 6. Use an AI agent as a collaborator—not an authority

An agent can accelerate inquiry, but it can also produce fluent mistakes. Use it to widen your thinking and expose weaknesses, not to replace evidence.

### Task A — Generate competing explanations

Ask an agent:

> I am investigating how pendulum length affects period. Give me three plausible explanations or models, their assumptions, and one observation that could distinguish each. Separate established physics from speculation and provide sources for factual claims.

Your job:
- identify whether the explanations are genuinely different;
- check the sources and equations;
- reject explanations that do not make testable predictions.

### Task B — Audit the experimental design

Ask:

> Critique this pendulum experiment. Identify confounding variables, measurement errors, safety issues, and changes that would make the test more informative. Do not assume my procedure is correct.

Your job:
- decide which criticisms matter most;
- distinguish practical limitations from fatal flaws;
- revise the method and explain why.

### Task C — Verify an analysis

If you collected physical data, give the agent your actual table; otherwise use the explicitly invented example, retaining its source label. Ask it to calculate periods, means, a T²-versus-L fit, units, and residuals.

Then independently verify at least:
- one period calculation;
- one mean;
- the fitted slope and its units;
- the conversion from slope to g;
- whether the data support the assumptions.

A script that runs successfully can still calculate the wrong quantity. An agent's confidence is not a quality check.

### Failure challenge

First read this fixed, deliberately fictional report without an agent:

> I changed the string length from 0.25 to 0.70 and the release angle from 5° to 30°. I timed a single oscillation at each setting and did not repeat the timings. I replaced one missing timing with a simulated value but labeled all values as laboratory measurements. My table gives lengths and times without units. Since my plotted points look close to a line, the equation is proven for all pendulums.

Identify each limitation or error, explain its consequence, and propose a correction. A single-cycle timing is not inherently invalid; here its limited precision and absence of repeats should be discussed separately from the confounded design, missing units, false provenance, and overgeneralized conclusion. Record your initial answer before asking an agent to critique the same report. Then identify any issue the agent missed or overstated. The fixed report is an invented assessment prompt, not a record of a learner or an agent run.

## 7. Practice: test your understanding

Answer before consulting an agent.

**Classification check:** classify each statement as an observation/measurement, interpretation, hypothesis, model, or conclusion, and explain your choices:
- “The bob passes the centre mark on each swing.”
- “The measured mean period for this setup was 1.27 s.”
- “A longer string causes a longer period.”
- “The ideal model predicts T = 2π√(L/g).”
- “These measurements are consistent with the model over the lengths tested.”

Then answer the questions below.

1. A learner says, "The bob is heavier, so the pendulum must swing faster." What evidence or model would you use to evaluate the claim?
2. Why time 10 cycles rather than one?
3. Why measure length to the centre of the bob?
4. If the period doubles, what does the ideal model predict about the length?
5. Your data fit a straight line in T² versus L but the intercept is clearly nonzero. Give at least three possible explanations.
6. Why does repeating a measurement not necessarily remove systematic error?
7. What would count as evidence against the small-angle model in your setup?
8. Which parts of an agent-generated analysis must you verify independently?

### Suggested answers and reasoning

1. The ideal simple-pendulum model predicts no dependence on bob mass under its assumptions. Test mass while keeping length and release angle controlled; check whether the apparatus introduces mass-dependent effects.
2. Timing more cycles makes reaction-time error a smaller fraction of the total measured time.
3. The model defines length from the pivot to the bob's centre of mass; a different reference introduces systematic error.
4. Since T² is proportional to L, doubling T implies four times the length.
5. Possible causes include a length zero-offset, inconsistent pivot geometry, non-small angles, timing bias, or model limitations. The data and setup are needed to distinguish them.
6. Repetition can reduce uncertainty from random variation in an average, but a consistent bias remains.
7. Look for a systematic mismatch between measured periods and the small-angle prediction as the release angle increases, while controlling other variables.
8. Units, formulas, data selection, calculations, fitting assumptions, and interpretation.

These are example lines of reasoning, not a substitute for analyzing your own measurements.

## 8. Transfer challenge: investigate a new phenomenon

Choose one question:
- Does the cooling rate of hot water depend on the container material?
- How does the angle of a ramp affect the time a toy car takes to travel a fixed distance?
- How does the length of a paper helicopter's rotor affect its fall time?
- Does changing the spacing of identical obstacles alter the flow pattern in a simple water channel?

For your chosen question, produce a one-page investigation plan containing:
1. the precise question;
2. an observation that motivated it;
3. at least two competing hypotheses;
4. variables and operational definitions;
5. a test procedure and safety considerations;
6. a data table design;
7. a prediction that could be wrong;
8. likely sources of uncertainty;
9. what evidence would change your conclusion.

If a controlled experiment is not feasible, explain why and propose an observational or computational alternative with its limitations.

## 9. Creation challenge: improve the investigation

Go beyond repeating the known experiment. Propose one extension:
- measure how release angle changes the period;
- compare different bob shapes to investigate air resistance;
- estimate local gravitational acceleration and discuss the limits of the estimate;
- compare a physical pendulum with the simple-pendulum model;
- build a low-cost timing sensor and validate it against manual timing.

Your extension must identify what is new, what is already known, what evidence would validate the result, and what would count as failure.

Originality is not merely choosing an unusual topic. It means making a meaningful contribution and being honest about its scope.

## 10. Assessment rubric

Assess each dimension separately. A polished report is not enough.

### Outcome-to-evidence alignment

| Learning outcome | Required evidence in this tutorial |
|---|---|
| Distinguish observation, interpretation, hypothesis, model, and conclusion | Classification check above, with reasons for at least two classifications |
| Turn curiosity into a precise question | Transfer plan states a focused, investigable question |
| Define variables and design a fair, repeatable test | Investigation plan defines variables, operational measurements, controls, and repeat procedure |
| Collect and inspect data, including uncertainty | Physical route: raw trial record including acquisition order, calculated periods, graph, variation and possible bias. Alternative route: traceable input and analysis only; mark physical collection not assessed. |
| Construct a model and state assumptions | Explanation of the simple-pendulum model, its assumptions, and the T²–L relation |
| Compare predictions with observations | T and T² plots, fitted-line interpretation, residual inspection, and bounded conclusion. For simulated or invented inputs, assess analysis and model interpretation, not empirical corroboration. |
| Use an agent while independently checking its work | Failure challenge plus independently checked calculation/source claims and a short agent-use record |
| Transfer the process and explain what remains unknown | Transfer challenge and reflection identify changed assumptions, evidence needed, and next question |

| Dimension | Developing | Competent | Strong |
|---|---|---|---|
| Question | Broad or not testable | Precise and investigable | Reveals a useful distinction or gap |
| Design | Variables unclear | Variables and controls are appropriate | Design anticipates confounders and alternatives |
| Evidence | Data lack context | Data and units are traceable | Uncertainty and limitations are analyzed |
| Model | Formula repeated without meaning | Assumptions and predictions explained | Model is tested, bounded, and compared with alternatives |
| Judgment | Accepts results uncritically | Conclusions match evidence | Actively seeks disconfirming evidence |
| Agent use | Copies output | Verifies important claims | Uses agent critique to improve inquiry and documents errors |
| Creation | Repeats a procedure | Proposes a testable extension | Justifies an original extension and specifies discriminating evidence and failure criteria; report actual execution and validation separately, if performed. |

**Scoring rule:** record the route, assistance used, and an evidence reference for each outcome. Use `not assessed` when the activity does not test that outcome; never convert missing evidence into either a pass or a failure. Score the seven rubric dimensions separately. In particular, distinguish proposing an extension from executing and validating it. These are proposed scoring rules, pending independent learning-design review and a real pilot.

**Minimum completion evidence**
- an investigation plan;
- an initial prediction or explanation completed before agent assistance;
- a traceable physical data record or a clearly labeled alternative dataset (the alternative demonstrates analysis but does not demonstrate physical data collection);
- at least one graph or structured analysis;
- a conclusion with limitations;
- a critique of one agent response;
- a transfer challenge.

## 11. Reflection

Write short answers:

- What did you believe before the investigation?
- Which observation most changed or refined your thinking?
- Which assumption mattered most?
- What did the agent get wrong, omit, or help you notice?
- What can you now explain without the agent?
- What question would you investigate next?

## 12. Sources and further study

1. Ling, S. J., Sanny, J., and Moebs, W. (2016). *University Physics Volume 1*. OpenStax, Rice University, §15.4, “Pendulums” (open textbook). This section defines the simple-pendulum idealization, derives the small-angle period equation, and discusses its dependence on length and gravitational acceleration: https://openstax.org/books/university-physics-volume-1/pages/15-4-pendulums
2. Taylor, B. N., and Kuyatt, C. E. (1994). *Guidelines for Evaluating and Expressing the Uncertainty of NIST Measurement Results*, NIST Technical Note 1297, §2, “Classification of Components of Uncertainty.” DOI: https://doi.org/10.6028/NIST.tn.1297. The section distinguishes uncertainty from error and cautions against treating random/systematic labels as a complete classification of uncertainty components: https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-2-classification-components-uncertainty
3. Tate, D. R. (1969). *Gravity Measurements and the Standards Laboratory*, National Bureau of Standards Technical Note 491, §§5–6. This note distinguishes local gravity values from the conventional standard-gravity value 9.80665 m/s²: https://nvlpubs.nist.gov/nistpubs/Legacy/TN/nbstechnicalnote491.pdf
4. Joint Committee for Guides in Metrology (JCGM). (2012). *International Vocabulary of Metrology — Basic and General Concepts and Associated Terms (VIM)*, 3rd edition, entry 2.26, “Measurement uncertainty” (JCGM 200:2012). This is the source for the formal definition of measurement uncertainty used above: https://jcgm.bipm.org/vim/en/2.26.html

5. JCGM (2012), *International Vocabulary of Metrology*, entry 4.14, “Resolution”: https://jcgm.bipm.org/vim/en/4.14.html; see also entry 4.15, display resolution: https://jcgm.bipm.org/vim/en/4.15.html (checked 2026-11-30).
6. JCGM (2012), *International Vocabulary of Metrology*, entry 2.21, “Measurement repeatability”: https://jcgm.bipm.org/vim/en/2.21.html (checked 2026-11-30).

7. NIST/SEMATECH, *e-Handbook of Statistical Methods*, §4.4.4.3, “How can I tell if there was drift in the measurement process?” (accessed 2026-12-21): https://itl.nist.gov/div898/handbook/pmd/section4/pmd443.htm — supports acquisition-order diagnostics and the confounding limitation of monotonically ordered predictors.

The value 9.81 m/s² is a rounded reference for classroom calculations, not a claim that local gravity is exactly the same everywhere. NIST's historical technical note explains the distinction between local gravity and the conventional standard-gravity value [3]. The ideal period equation is standard introductory mechanics, subject to the assumptions stated above.

**Source-maintenance note:** the OpenStax pendulum derivation, NIST uncertainty terminology, and standard-versus-local gravity reference were checked against the cited sections on 2026-11-09. These are source checks, not independent subject-matter review. A qualified reviewer must still assess the full tutorial, its experimental advice, and its suitability for the intended learners before publication.

## 13. Review record

- Authoring status: instructional draft, version 0.2.7
- Agent-assisted source and structure check: 2026-11-09; OpenStax pendulum derivation, NIST uncertainty terminology, and standard/local gravity reference checked against cited sections
- Supplemental agent-assisted source check: 2026-11-16; VIM 2.26 definition verified, and OpenStax small-angle precision wording clarified
- Reproducible arithmetic companion added: 2026-11-23; inputs are invented and explicitly *not* physical data; independent executable and physical reproducibility review still pending
- Agent-assisted terminology and procedure check: 2026-11-30; VIM 2.21, 4.14 and 4.15 checked; clarified full-cycle timing, prerequisites, and evidence routes. Physical-run and learner-pilot protocol added, not executed.
- Assessment alignment revision: 2026-12-07; fixed fictional critique prompt, independent-first response, origin-aware evidence routes and explicit not-assessed rule. No learner results or independent review asserted.
- Experimental-design revision: 2026-12-21; proposed shuffled length blocks, recorded actual acquisition order, and distinguished mean-fit residuals from trial-level time-order diagnostics. No measurements or review outcomes asserted.
- Acquisition-record revision: 2026-12-28; distinguish target and actual length, record actual cycle counts and exclusions, and make the introductory grouping convention explicit. Added an empty CSV template; no actual data or pilot outcomes asserted.
- Independent subject-matter review: pending
- Independent learning-design review: pending
- Learner pilot: pending
- Accessibility review: pending
- Physical/computational reproducibility check: pending
- Qualified-review date: pending

Do not label this tutorial validated until qualified subject review and a learner pilot have been completed and documented.
