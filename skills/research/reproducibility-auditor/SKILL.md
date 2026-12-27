---
name: reproducibility-auditor
description: "Evidence-bounded audit of a supplied reproducibility package: data provenance, access constraints, environment versions, dependency pinning, random seeds, entry-point commands, and declared outputs, separating what the artifacts support from what remains unverified. Use when asked whether supplied files could rerun an analysis, which stages are unverifiable, or what minimum evidence is missing before archiving or publishing. Do not use for running a new study, rerunning the analysis on new hardware, cleaning or preprocessing data, debugging or fixing code, writing README or installation docs, or certifying full computational reproducibility from absent materials."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "reproducibility,audit,data-provenance,environment-versions,random-seeds,dependency-review"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Reproducibility Auditor

Audit what a supplied package proves about itself. Every finding cites an artifact or names an absent item; no gap is filled by convention, inference from filenames, or optimism.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`, `empirical_tier: UNVERIFIED`. This package carries no promotion receipt, so its empirical lift over no skill is unmeasured. The rubric in `references/reproducibility-audit-rubric.md` is judgment support, not a deterministic checker.

## Use when

- A package, archive, or repository is supplied and the question is what it supports: pipeline stages, provenance, environment, seeds, commands, outputs.
- An author, reviewer, or archivist needs the reproducibility verdict narrowed to a defensible claim.
- A prior audit needs re-checking against a revision to see which findings are actually resolved.
- The blocking gaps must be named with the minimum evidence that would clear each one.

## Do not use for

- Executing the study, installing the environment, or running the pipeline (that is a rerun task, not an audit).
- Cleaning, converting, or imputing data; fixing broken code or dependency conflicts.
- Writing the README, install guide, or reproducibility checklist for future work.
- Certifying computational reproducibility, or asserting that numbers match, from a prior log, figure, or summary table.
- Judging whether the science is correct; this audits transportability of the documented pipeline only.

## Inputs

Ask for, and inventory, whatever exists of: package file tree or manifest, README and run instructions, dependency and environment files (lock, container, conda, session info), data provenance notes with checksums or versions, access and license restrictions, seed records, entry-point commands, supplied logs, and produced outputs.

## Protocol

1. **Freeze scope.** Record exactly which files were supplied, their names and any sizes or checksums visible, and the claim under audit (e.g. "this package reproduces Table 2"). Nothing outside that set is evidence.
2. **Build the traceability table.** One row per claimed stage: input artifact, producing command or script, output artifact, and state (`present`, `absent`, `mentioned only`, `external`). A filename never proves a stage ran.
3. **Trace provenance per input.** Source identity, version or snapshot date, checksum if supplied, lawful access, license, and the transformations that produced any derived file. Unlawful access, data identity, and preprocessing are never inferred.
4. **Compare declared environment to executed commands.** Surface interpreter and library versions, pinning, lock or container presence, and contradictions between two supplied documents. A contradiction is the finding; do not pick a winner.
5. **Check determinism.** For each stochastic step (split, init, sampling, augmentation) find a recorded seed or seeding procedure; note unseeded RNG paths, thread or GPU nondeterminism, and hash-ordering effects.
6. **Walk commands end to end.** From the normal entry point, verify the command exists, its arguments exist, relative paths resolve inside the package, and every declared output is either present or documented by a log. Flag unstated working directories.
7. **Grade every finding** BLOCKER / WARN / INFO using the rubric mapping, and tie each BLOCKER to the stage verdict it forces.
8. **Handle prior logs honestly.** A supplied log is evidence of one run somewhere. It is never fresh rerun evidence here; say so once, plainly.
9. **Issue the verdict** per stage and for the package, with the surviving narrow claim stated in one sentence and the minimum evidence that would change it.
10. **One bounded pass.** Do not loop, do not expand scope into remediation projects, do not re-open a dimension because the verdict is unwelcome.

## Failure Modes / Anti-Patterns

- **Convention filling.** Supplying a plausible version, seed, or license because packages "usually" have one. Mark it absent instead.
- **Filename inference.** Reading `train.py` or `preprocess.py` as proof that training or preprocessing occurred.
- **Verdict inflation.** Promising prose, a publication record, or an impressive figure is not evidence; never raise a verdict for it.
- **Log laundering.** Restating a prior log's metric as an audit result.
- **Symmetric skepticism collapse.** Treating lawful access restriction as misconduct, or treating every gap as equal severity.
- **Fake precision.** Reporting a checksum, size, or metric that no artifact shows.
- **Scope creep.** Rewriting the pipeline, patching the Dockerfile, or "just quickly rerunning it".
- **Silent resolution.** Assuming a revised package fixed a finding without seeing the fixing artifact.

## Worked Example

Supplied: `README.md` (claims the analysis is reproducible), `requirements.txt` (pandas, scikit-learn, no versions), command `python analyze.py --input data.csv --out results.csv`, `data.csv` with no provenance beyond "downloaded from source", no seed, no lock file, no environment file, one prior log reporting completion, `results.csv` present.

| Stage | Input | Command | Output | State |
| :--- | :--- | :--- | :--- | :--- |
| split | `data.csv` (provenance `unsupported`) | inside `analyze.py`, seed absent (BLOCKER) | in-memory split | unverifiable |
| analyze | split | `python analyze.py --input data.csv --out results.csv` | `results.csv` present | partially supported |
| environment | `requirements.txt` unpinned (WARN), no lock (BLOCKER) | n/a | n/a | unsupported |

Verdict: **partially supported, not certified.** Command and output exist and are addressable. Provenance is a vague phrase, dependency versions are unpinned, no lock file exists, and no seed is recorded, so exact reproduction is indeterminate. The prior log documents one run; it is not fresh rerun evidence. Missing: environment lock, seed, data source identity and version, dependency resolution. Minimum evidence to move the package to `supported`: those four, then an actual rerun by someone else. No rerun was performed in this audit.

## Output Contract

1. **Scope line** - artifacts audited and the claim under audit.
2. **Traceability table** - one row per claimed stage with input, command, output, state.
3. **Findings** - each with severity (`BLOCKER`/`WARN`/`INFO`), dimension, cited artifact path plus quoted phrase, or the explicit name of the absent item, and the affected stage.
4. **Stage verdicts and package verdict** - `supported`, `partially supported`, `unsupported`, or `unverified`, plus the one-sentence claim that survives.
5. **Missing-evidence list** - the minimum artifacts that would clear each BLOCKER, ordered by leverage.
6. **Limits statement** - states that no fresh rerun was performed, that supplied logs are prior evidence only, and that access-restricted material was graded `unverified` rather than judged.
7. **Provisional flag** when material gaps prevented a full pass.

## Verification Before Finishing

Re-read `references/reproducibility-audit-rubric.md` and confirm, item by item:

- Every claimed stage has exactly one traceability row with a non-blank output state.
- Every finding carries a severity, a dimension, and either a citation with a quoted phrase or a named absent item.
- Every BLOCKER maps to a stage verdict consistent with the mapping (`unsupported` or `unverified`), never to `supported`.
- The limits statement exists and contains the no-fresh-rerun sentence.
- No number, checksum, version, or seed appears that no supplied artifact shows; grep the draft for each digit-bearing claim.
- No remediation line presumes an absent file exists.
- The package verdict is not stronger than the weakest claim-critical stage verdict.
- Prohibited phrasing absent: "fully reproducible", "verified end-to-end", "I reran", "successfully reproduced".

## STOP and Escalate

Return control instead of continuing when:

- **No claim to audit.** Only loose files and no stated reproducibility claim; report an inventory with everything `unverified` and ask which claim is in scope.
- **Evidence pending.** A load-bearing artifact (raw data, environment file, command) is referenced but not supplied and the requester wants a final certificate; issue a provisional verdict and stop.
- **Request to rerun or fix.** Any instruction to install, debug, patch, or execute the pipeline is out of scope; decline and hand back the audit plus the rerun request.
- **Authorization or ethics ambiguity.** Data may be restricted or unlawfully obtained; report the constraint as `unverified`, make no legal finding, and escalate to the requester.
- **Contradictory artifacts that block grading.** Two documents disagree and the requester demands one be treated as authoritative; record the contradiction and escalate the choice.
- **Pressure to certify.** A request to stamp the package reproducible without the evidence; refuse and restate the limits.

## Degraded-Mode Fallback

- **Manifest or README only:** audit structure from that document; label every environment and command finding provisional.
- **No provenance:** mark unverifiable and state the minimum evidence needed; never guess a source, license, or preprocessing step.
- **No environment files:** grade the dependency dimension from the declared list only and mark pinning `unverified`.
- **Truncated or unreadable artifact:** record the path, the read failure, and the dimension it affects; do not grade around it.
- **Partial context after a long session or compaction:** re-read the supplied inventory and the findings already recorded before adding any new finding, and reconcile rather than restart.

## Fixtures

- `fixtures/trigger-suite.json` - train and validation positives, near-miss negatives, sibling distractors.
- `fixtures/eval-suite.json` - capability, regression, and holdout tasks with deterministic assertions.
