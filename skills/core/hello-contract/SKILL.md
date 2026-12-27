---
name: hello-contract
description: Demonstrate a minimal portable skill contract for validating catalog builds, CI, and adapter exports. Use when validating a minimal SKILL.md package, running the static lint gate, or smoke-testing skill installation. Do not use for production tasks, real vulnerability detection, or authorization decisions.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# hello-contract

A minimal, verifier-backed skill contract used to prove that the library's build, lint, and install pipeline works end to end. It validates one contract Markdown file (or every `*.md` in a directory) for a title header, required sections, required fields, an explicit negative boundary, and placeholder/incomplete-content markers.

Honest status of this package: `LAYER1_ONLY`, `depth_tier: verifier-backed` (clean static lint plus the bundled stdlib verifier in `scripts/validate_contract.py`). No SHA-pinned `promotion-receipt.json` bound to this `SKILL.md` revision exists in this directory, so empirical `2×2 Verified` is unmeasured for this revision. Static lint alone never grants `status: VERIFIED`.

## Inputs Expected

- `<target-path>`: a contract Markdown file, or a directory whose `*.md` files are validated together.
- `--format {text,json}` (default `text`) and `--dry-run` (report only, never fail) on the bundled verifier.

## Execution Protocol

1. `read_target` the contract file, or list the directory's `*.md` files.
2. Run the bundled verifier: `python scripts/validate_contract.py <target-path> --dry-run --format json`.
3. Confirm the verdict line reads `Verdict: PASS` with zero blocker findings; clean input exits `0`, incomplete input exits non-zero.
4. `verify_state` that `references/hello-contract.md`, `scripts/validate_contract.py`, `fixtures/contract-good.md`, and `fixtures/contract-bad.md` exist on disk before publishing.
5. `emit_report` with `STATUS`, `FINDINGS`, and `NEXT_STEP`.

## Failure Modes / Anti-Patterns

- **Missing title header**: a contract without an `H1`/`H2` title cannot be attributed to a skill.
- **Missing required sections**: no output contract, STOP/escalation rules, or purpose description leaves the contract unenforceable.
- **Missing negative boundary**: no `Do not use for ...` / `not for` / `avoid` phrase makes the skill's scope ambiguous.
- **Placeholder content**: `TODO`, `TBD`, `FIXME`, `PLACEHOLDER`, `lorem ipsum`, or `XXX` markers mean the contract is incomplete.
- **Silent pass**: never report `PASS` on an unreadable or missing target; missing input is an error (exit 2), not a clean result.

## Worked Example

Given `fixtures/contract-good.md` (titled, sections complete, negative boundary present, no placeholders):

```
$ python scripts/validate_contract.py fixtures/contract-good.md --format text
Contract Validation: fixtures/contract-good.md
Verdict: PASS | Mode: gate
Files scanned: 1 | CRITICAL: 0 | total findings: 0
Findings: none
```
exit code `0`.

Given `fixtures/contract-bad.md` (missing output contract, `TODO`/`TBD` placeholders, no negative boundary):

```
$ python scripts/validate_contract.py fixtures/contract-bad.md
Verdict: FAIL | Mode: gate
Files scanned: 1 | CRITICAL: 5 | total findings: 5
[CRITICAL] MISSING_OUTPUT_CONTRACT fixtures/contract-bad.md:0 - Missing Output Contract section.
[CRITICAL] PLACEHOLDER_CONTENT fixtures/contract-bad.md:4 - Placeholder/incomplete content: ... (line 4).
```
exit code `1`.

## Output Contract

- `STATUS`: `PASS` or `FAIL`
- `FINDINGS`: list of findings, each with `severity`, `rule`, `path`, `line`, `message`
- `NEXT_STEP`: one concrete action
- Exit code `0` on PASS or `--dry-run`; non-zero (`1`) fail-closed on blockers; `2` on usage or I/O error.

## Verification Before Finishing

- Smoke-test the bundled verifier on both fixtures:
  - `python scripts/validate_contract.py fixtures/contract-good.md --format text` → expect exit `0`, `Verdict: PASS`.
  - `python scripts/validate_contract.py fixtures/contract-bad.md` → expect non-zero exit, `Verdict: FAIL`.
- Run the repo strict-quality lint gate from the repo root: `lint_skill.py --strict-quality skills/core/hello-contract` → expect `STATUS: PASS (blockers=0, warnings=0)` and `DEPTH TIER: verifier-backed`.

## STOP and Escalation Rules

- `STOP` if `<target-path>` is missing or unreadable → exit `2`; never fabricate a result.
- `STOP` if the contract has blocker findings → report `FAIL`; do not publish or promote.
- `ESCALATE` if remediation requires rewriting required fields or scope boundaries: `[ESCALATE] REASON: <text> | BLOCKED_STEP: <n> | EVIDENCE: <redacted refs> | REQUIRED_DECISION: <text>`.

## Degraded-Mode Fallbacks

- **No local script execution:** apply `references/hello-contract.md` manually, print `python scripts/validate_contract.py <target-path> --dry-run --format json`, and tag `[UNVERIFIED-LOCAL-RUN]`.
- **Many files:** validate one `*.md` at a time and emit plain lines: `SEV: <CRITICAL|MODERATE|MINOR> | RULE: <rule-id> | PATH: <relpath:line> | MESSAGE: <detail>`.
- **Post-compaction re-anchoring:** re-read the modified contract on disk and re-run `scripts/validate_contract.py --dry-run --format json` before issuing `PASS`.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
- `fixtures/contract-good.md`
- `fixtures/contract-bad.md`
