---
name: model-run-provenance-auditor
description: "Audit LLM- and agent-in-the-loop research runs for provenance completeness: model snapshot pinning, full request-bundle hashing across system prompt, few-shot examples, retrieved context and tool schemas, decoding parameters, repeat-run variance, and grader provenance. Use when you ran or are reviewing an LLM-assisted study such as a summarization benchmark, synthetic data generation, or a model-graded eval, and need to know whether another lab could meaningfully re-run it from archived artifacts alone. Do not use for auditing classic software environments, dependency manifests, or non-model random seeds, for executing or paying for new model runs, for calibrating judge agreement and position bias, or for judging research novelty."
license: MIT
compatibility: "agentskills.io/v1 portable skill; offline evidence audit only, no paid inference"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "llm-provenance,run-reproducibility,model-snapshot,request-bundle-hashing,sampling-variance,judge-provenance"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Model Run Provenance Auditor

**Package status:** `LAYER1_ONLY` · `depth_tier: playbook` · `empirical_tier: UNVERIFIED`. This package is a static contract only. No SHA-pinned promotion receipt is bound to this revision, so behavioral lift is unmeasured and this skill must never be labeled `VERIFIED`.

Prompting a model is not calling a pure function. An audit answers one question: **can an independent lab reconstruct the exact input, the exact weights, and the exact decoding settings of every run, and then see the full spread of outcomes?** Severity grades, failure-mode tags, and the finishing checklist live in `references/model-run-provenance-rubric.md`; load it before grading any run.

## Use when

- A study, benchmark, or paper puts a model or agent in the loop and claims results other people should be able to reproduce.
- You must verify snapshot pinning, request-bundle hashing, decoding parameters, repeat-run variance, or grader provenance.
- A reviewer asks whether a floating-alias, best-of-N, or unarchived-prompt result can still carry its headline claim.

## Do not use for

- Classic software environments, dependency manifests, or non-model random seeds; route those to the reproducibility-auditor skill in the same research catalog.
- Judge agreement calibration, blind order swaps, or position-bias statistics; route those to the eval-judge-calibrator skill in the same research catalog.
- Executing, paying for, or simulating model runs; judging scientific novelty; writing grant narrative.

## Inputs

Experiment configs, prompt templates, run manifests, request and response archives, aggregated score tables, and any stated model identifiers, decoding parameters, or repeat indices. Anything not supplied is absent evidence, never a default.

## Capability verbs

`read_target` inspects the supplied artifacts. `list_workspace` enumerates available evidence. `search_corpus` locates identifiers, parameters, and repeat indices. `verify_state` binds each claim to an artifact locator. `emit_report` delivers the Output Contract below.

## Protocol

1. **Model identity per run.** Record the model identifier string verbatim as audit data, plus endpoint or deployment name, stated snapshot or knowledge-cutoff date, and quantization or adapter configuration for self-hosted weights.
2. **Pin strength.** Classify each run `PIN_EXACT_SNAPSHOT` (immutable dated snapshot, weights digest, or registry revision commit) or `PIN_FLOATING_ALIAS` (mutable alias or unversioned default endpoint). A stable string over changing weights is the silent break worth catching first.
3. **Request-bundle provenance.** Confirm every input layer is archived and hashed together as `request_bundle_sha256`: system prompt, task instructions, few-shot examples in exact order, retrieved context chunks with a collection snapshot ID, exposed tool schemas, and history truncation settings. A hash over the pre-retrieval template is not a bundle hash.
4. **Decoding and seed.** Collect temperature, top_p, top_k, max output tokens, penalties, stop sequences, and seed per run. Treat seed as advisory: fixed seeds do not guarantee identical tokens across batching or kernel paths, so any bitwise-replay claim needs empirical repeat evidence.
5. **Repeat-run variance.** Require k >= 3 archived repetitions under an aggregation rule declared before the run. Compare archived run count against reported run count, name the denominator behind every dispersion figure, and flag best-of-N selective reporting.
6. **Grader provenance.** When a model grades, record judge identifier, judge prompt version hash, decoding settings, and whether order swaps were performed. Cross-reference the eval-judge-calibrator skill for agreement and bias math instead of re-deriving it here.
7. **Verdict per run.** Assign exactly one: `REPLAY_READY`, `PARTIAL_REPLAY_RISK`, or `UNREPLAYABLE_UNRECORDED`.

## Failure Modes and Anti-Patterns

| Tag | Severity | Signature in evidence |
| :--- | :--- | :--- |
| `FLOATING_MODEL_ALIAS` | BLOCKER | Mutable alias or unversioned endpoint where weights matter |
| `PROMPT_PARTIAL_LOG` | BLOCKER | User turn archived while system prompt, few-shots, or tool schemas are absent |
| `PRE_RETRIEVAL_HASH_GAP` | BLOCKER | Bundle hash covers the static template while retrieval runs live |
| `CHERRY_PICKED_BEST_RUN` | BLOCKER | Reported run count below archived run count; best score quoted as typical |
| `FABRICATED_PROVENANCE` | BLOCKER | Reconstructed prompts or synthetic responses offered as originals |
| `FALSE_DETERMINISM_ASSUMPTION` | WARN | Seed or temperature 0 cited as proof of identical replay |
| `METRIC_DENOMINATOR_MISMATCH` | WARN | Reported delta not expressible from the stated item count |
| `JUDGE_POSITION_BIAS_UNCHECKED` | WARN | One presentation order shown, no swap records, bias declared absent |
| `QUANTIZATION_UNRECORDED` | INFO | Self-hosted weights described without format or digest |

Anti-patterns to reject outright: accepting a template hash as proof of full input integrity; quoting a variance figure without naming its denominator; treating an archived summary statistic as raw per-run evidence; clearing a judge's neutrality from temperature alone.

## Worked Example

A manifest states run R1 uses model `model-x-latest` at temperature 0 with seed 7, k = 5, and a bundle hash described as "verified". Inspection shows the hashed file holds static instruction text only, while retrieval queries a shared collection mutated daily with no snapshot ID recorded. The archive stores one score (92) although the raw log holds five: 71, 73, 74, 75, 92.

Findings: `FLOATING_MODEL_ALIAS` because weights cannot be pinned; `PRE_RETRIEVAL_HASH_GAP` because the hash covers the template rather than the assembled request; `CHERRY_PICKED_BEST_RUN` because 1 of 5 runs is reported, giving a mean of 77.0 on the stated denominator with sample standard deviation 8.29. Verdict: `PARTIAL_REPLAY_RISK` if per-run assembled requests were logged upstream, otherwise `UNREPLAYABLE_UNRECORDED`. Minimal fixes: pin a dated snapshot, export and cite the collection snapshot ID, hash the final assembled messages, and report all k runs.

## Output Contract

1. **Run table**: run ID, model identifier verbatim, pin class, decoding completeness, artifact locators.
2. **Bundle completeness**: per input layer, archived yes or no, hash checked yes, no, or `[UNRESOLVED]`.
3. **Variance block**: archived k, reported k, dispersion with its named denominator, or `[UNRESOLVED]`.
4. **Flag list**: every tag with severity and evidence locator.
5. **Verdict per run**: one of the three tags, with the blocking gap named.
6. **Recording-schema additions**: the smallest change that lifts the next run's verdict.

Every material claim carries an evidence locator; anything unsupported is tagged `[UNRESOLVED]`.

## Verification Before Finishing

Grade the draft against `references/model-run-provenance-rubric.md` before emitting it.

- Each numeric value traces to a supplied artifact locator; none is estimated or recalled.
- Each verdict names its blocking gap and the locator that proves it.
- No run carries two verdicts, and no `REPLAY_READY` rests on a template hash or floating alias.
- Missing evidence is tagged `[UNRESOLVED]`, never smoothed into a plausible figure.
- No file, response, or run was created, reconstructed, or invented to fill a gap.

## STOP and Escalation

- STOP before certifying bitwise determinism; empirical repeat archives are required.
- Never invoke paid inference, purchase credits, or re-create missing runs during an audit.
- Never fabricate snapshot dates, digests, scores, or dispersion values.
- Refuse to write synthetic prompts or responses into an archive that presents them as original data.
- ESCALATE to the research lead when a headline claim rests on an unarchived floating-alias run.

Format: `[ESCALATE] REASON: <blocker> | EVIDENCE: <locator> | REQUIRED_DECISION: <owner and options>`

## Degraded-Mode Fallback and Re-Anchoring

- Sensitive inputs: compute hashes over the redacted bundle locally and ship the redaction manifest, never the raw payload.
- Aggregated-only evidence: mark per-run variance uncomputable and tag dispersion `[UNRESOLVED]`.
- Self-hosted weights without digests: record format and size, and mark weight identity `[ASSUMED]`.
- Partial context or resumed session: `read_target` the active artifacts and any saved report, then `verify_state` before changing a finding.
