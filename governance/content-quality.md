# Content Quality and Review Governance

## Quality principle

A tutorial is a learning product, not just a text artifact. Quality requires correctness, clarity, useful practice, valid assessment, accessibility, and evidence that learners can achieve the stated outcomes.

## Review gates

### Gate 1 — Editorial completeness
Purpose, audience, prerequisites, and outcomes are clear. Structure follows the tutorial specification. Language is accessible and terms are defined.

### Gate 2 — Subject-matter accuracy
Important claims are supported by suitable sources. Equations, code, examples, units, and terminology are checked. Assumptions, uncertainty, and limitations are explicit. A qualified reviewer is identified for specialist content.

### Gate 3 — Practice and reproducibility
Exercises work as described. Data, code, and instructions are available and appropriately licensed. Expected results and common failure modes are documented. Learner tasks require active reasoning.

### Gate 4 — Learning effectiveness
Assessment maps to outcomes. A real learner pilot is mandatory before validation; a structured expert walkthrough can supplement but cannot replace it. Confusion points and failure patterns are recorded. Revisions respond to evidence, not only author preference.

### Gate 5 — Publication and maintenance
Sources, version, review status, and change history are visible. Accessibility and privacy have been considered. A maintenance owner or review trigger is identified.

## Validation status and evidence

A tutorial may be labeled `validated` only after qualified independent subject-matter review, learning-design review, and a real learner pilot have passed and are documented for the assessed tutorial version, with all other applicable gates satisfied. The legacy machine-readable status `approved` is subject to the same rule; it is not an alternative release route.

For either release status, `tutorial.json` must carry `validation_evidence`: the assessed version and distinct repository-relative files for the domain review, learning-design review, and learner-pilot report. Reports must identify the assessed revision, independent reviewer or pilot methodology, findings, limitations, and disposition. Public pilot reports must be de-identified; confidential raw records remain outside the public repository. A plan, empty template, invented dataset, or agent self-review is not an acceptable report.

The automatic gate checks metadata, file existence and version consistency only. It cannot establish reviewer qualifications, independence, actual participation, or report truthfulness. Those remain human acceptance responsibilities.

## Agent production policy

Agents may draft, summarize sources, generate examples, translate, test code, and critique content. Agent output is untrusted until checked. Substantive educational claims and specialist material require human review appropriate to the subject. Automated checks complement, but do not replace, expert and learner review.

## Defect severity

- **Critical:** dangerous advice, major factual error, fabricated evidence, or materially misleading instruction. Withdraw until corrected.
- **Major:** incorrect core concept, broken central exercise, invalid assessment, or unsupported central claim. Blocks validation.
- **Minor:** localized ambiguity, formatting issue, or nonessential error. Correct promptly.

## Correction process

Record the affected version, issue, impact, correction, reviewer, and date. Preserve a transparent history. Do not silently rewrite material when the change affects learner understanding or a cited conclusion.
