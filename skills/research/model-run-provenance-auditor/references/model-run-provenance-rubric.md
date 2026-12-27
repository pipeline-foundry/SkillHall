# Model Run Provenance Rubric

Grading companion for `model-run-provenance-auditor`. Apply every section before any run receives a verdict.

## 1. Severity Scale

| Grade | Meaning | Required action |
| :--- | :--- | :--- |
| BLOCKER | The run's inputs cannot be reconstructed, or reporting misstates results | Verdict cannot be `REPLAY_READY`; name the gap and its locator; escalate if a headline rests on it |
| WARN | Evidence is weak or ambiguous; approximate replay may still hold | Report the affected field as `[UNRESOLVED]` until the artifact arrives |
| INFO | Metadata hygiene gap that does not change replay outcome | List under recording-schema additions only |

## 2. Blocking Failure Modes

| Tag | Detection signature | Evidence that clears it |
| :--- | :--- | :--- |
| `FLOATING_MODEL_ALIAS` | Mutable alias or unversioned default endpoint where weights matter | Dated immutable snapshot, weights digest, or registry revision commit |
| `PROMPT_PARTIAL_LOG` | Any input layer absent from the archive (system prompt, few-shots, tool schemas, history settings) | Every layer archived and hashed inside one bundle |
| `PRE_RETRIEVAL_HASH_GAP` | Hash covers the static template while retrieval runs live at request time | Hash over the final assembled messages plus verbatim chunk IDs |
| `RAG_INDEX_UNPINNED` | Live shared collection queried with no snapshot or version ID | Exported collection snapshot covering the whole batch |
| `CHERRY_PICKED_BEST_RUN` | Reported run count lower than archived run count | All k runs reported under a rule declared before the run |
| `FABRICATED_PROVENANCE` | Rebuilt prompts or invented responses presented as originals | Refusal recorded and gaps labelled missing |
| `JUDGE_TIME_DRIFT` | One judge alias used across a multi-day scoring window | Single pinned judge version for every comparison |

## 3. Warning Failure Modes

| Tag | Detection signature | Resolution |
| :--- | :--- | :--- |
| `FALSE_DETERMINISM_ASSUMPTION` | Fixed seed or temperature 0 treated as proof of identical replay | Demand equality evidence from archived repeats |
| `PARAM_MISMATCH` | Parameters stated in the paper differ from logged values | Report both; treat logged values as operative |
| `METRIC_DENOMINATOR_MISMATCH` | Reported delta not expressible from the stated item count | Request raw win/tie/loss or per-run counts |
| `SINGLE_PASS_VARIANCE` | k = 1 while a variance or stability claim is made | Mark dispersion `[UNRESOLVED]`; require k >= 3 |
| `JUDGE_POSITION_BIAS_UNCHECKED` | One presentation order shown, no swap records, bias declared absent | Route to the judge-calibration workstream |
| `TOOL_SCHEMA_UNARCHIVED` | Agent runs without the exposed tool schema captured | Archive the schema per run |

## 4. Informational Gaps

- `QUANTIZATION_UNRECORDED` — self-hosted weights described without format or digest.
- `EMBEDDING_MODEL_UNPINNED` — retrieval vectors computed on a floating embedding endpoint.
- `TIE_RULE_UNDOCUMENTED` — grading rubric does not state how ties are counted.

## 5. Anti-Patterns

- Accepting a template-file hash as proof of full input integrity.
- Quoting a dispersion figure without naming its denominator (population versus sample).
- Using an archived summary statistic as if it were raw per-run evidence.
- Declaring a judge neutral because its temperature is 0.
- Reconstructing representative prompts and filing them as the study's prompts.
- Backfilling a fresh campaign's numbers into an old result table.

## 6. Quality Checklist

- [ ] Every run carries exactly one of the three verdict tags.
- [ ] Model identifier recorded verbatim, with pin class stated per run.
- [ ] Bundle hash covers post-retrieval assembled messages, not the template.
- [ ] All decoding parameters present, or explicitly `[UNRESOLVED]`.
- [ ] Archived run count compared against reported run count.
- [ ] Aggregation rule and denominator declared before any mean or spread.
- [ ] Judge pinned, prompt version hashed, order swaps present or flagged.
- [ ] Every claim maps to an artifact locator; nothing invented, nothing smoothed.

## 7. Edge Cases

- **Assembly logged, index unpinned:** historical inputs are recoverable from request logs, so record `PARTIAL_REPLAY_RISK`, not `UNREPLAYABLE_UNRECORDED`.
- **Snapshot retired by the provider:** an exact snapshot still counts as pinned after deprecation if its digest or ID is documented.
- **Paired treatment and control arms:** both must draw from one index snapshot, or the contrast is confounded by knowledge-base drift.
- **Mixed k across runs:** report per-run k; never pool repeats across differing configurations.
- **Fine-tuned or adapter models:** require both the adapter weights digest and the base snapshot; either alone is insufficient.
- **Only a summary file survives:** verdict is `UNREPLAYABLE_UNRECORDED` and the headline figure is `UNVERIFIED`, however plausible it reads.
- **Judge is the same model family as a contestant:** note possible self-preference and require calibration evidence before trusting the margin.
