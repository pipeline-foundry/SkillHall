---
name: verifier-command-mapper
description: "Maps abstract verification verbs and acceptance checks from portable instructions to exact, evidence-backed local build, test, lint, and schema commands in a specific repository. Use when portable instructions mention run_verifier or verify_state and you must name the real command for this codebase without guessing. Do not use for auditing test-suite quality or missing assertions, running untrusted remote install scripts, rewriting build configuration, or executing deploy and database-reset targets."
license: MIT
compatibility: "Python 3.10+; stdlib only; read-only audit; no network access"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "verifier-mapping,build-commands,local-checks,portable-verbs,command-binding"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Verifier Command Mapper

Portable skills say run_verifier; a real repository says `pytest tests/billing -q` or
`pnpm run typecheck`. This skill binds abstract checks to concrete commands **only** when
the project's own files prove those commands exist, and it names every gap explicitly.

Layer 1 static contract verification only. Empirical effectiveness is unmeasured.

## Use when

- Portable instructions contain `run_verifier` or `verify_state` steps and you must resolve them.
- You need the exact local command set for a change set before opening a pull request.
- A monorepo needs per-package commands with correct working directories.
- You must separate safe read-only checks from destructive maintenance targets.
- A reviewer asks which required checks have no implementation in this repository.

## Do not use for

- Judging whether existing tests are meaningful, well-asserted, or adequately covering logic.
- Installing toolchains from remote scripts, or any networked provisioning.
- Creating, rewriting, or cleaning up build configuration and CI definitions.
- Running deploys, database resets, or artifact deletion as "proof it works".

## Inputs

- The abstract obligation list: unit tests, static type check, schema validation, build check, smoke check.
- Project-controlled evidence: `package.json` scripts, `pyproject.toml`, `Cargo.toml`, `Makefile`, Justfile, tox/nox files, CI workflow steps.
- Local runtime reality: which binaries answer a version query, which services are absent.

## Protocol

1. **Decompose.** Split the abstract checks into discrete obligations. One obligation per row;
   never merge "run all checks" into a single opaque row.
2. **Gather candidates from project-controlled sources only.** Read manifests, build scripts,
   and CI step definitions. Record the exact file and, where available, the line for each candidate.
3. **Cross-check existence.** Confirm a flag or target against the repository, not against memory.
   When a Makefile target and a CI step run the same command, cite both and mark it cross-verified.
4. **Scope per module.** Prefer a targeted command for the changed path, and record the full-suite
   command separately as the pre-merge gate.
5. **Normalize the binding.** For each mapped obligation record: command string, working directory,
   source file and key, expected success exit code, expected failure signal, prerequisites, ordering.
6. **Classify every row.** Assign exactly one evidence class: `MAPPED`, `PARTIAL_SUBSTITUTE`,
   `UNMAPPED`, `BLOCKED_MISSING_TOOLING`, `BLOCKED_MISSING_PREREQ`, `DESTRUCTIVE_EXCLUDED`, `WATCH`.
7. **Order fast to slow.** Static lint and schema validation first, then typecheck, then unit tests,
   then integration or end-to-end. Note which pairs contend for a fixed port and cannot run together.
8. **Audit before delivering.** Run `scripts/audit_binding_matrix.py` on the drafted matrix and
   resolve every BLOCKER finding.

## Worked example

Obligation: "the portable skill requires schema validation". Repository supplies a Makefile target
`openapi-check` and a CI step on line 40 running the same command.

Correct binding:

- Command: the repository's validator entrypoint, run as `python validate_openapi.py --spec api/openapi.yaml --ci`
- Working directory: repo root
- Source: Makefile target `openapi-check` and the CI workflow line 40 — both agree, cross-verified
- Exit: 0 on success; non-zero when the spec drifts from the implementation
- Status: `MAPPED`

Contrast: obligation "generated client is not stale" with no codegen target anywhere in the
manifests, Makefile, or CI. Correct handling is `UNMAPPED`, listing the three sources actually
inspected, and stating that no substitute is claimed for drift coverage. Inventing
`pnpm codegen --check` is the failure this skill exists to prevent.

## Failure modes

| Mode | Signal | Required handling |
|---|---|---|
| Invented command | Target or flag absent from every cited manifest | Withdraw it; classify `UNMAPPED` |
| Provenance-free mapping | Command with no file, target, or CI reference | Attach the source or drop the row |
| Missing exit contract | No expected exit code or failure signal | Add both before delivery |
| Status-free row | Reader cannot tell mapped from guessed | Assign one evidence class |
| Destructive target as a check | Deploy, database reset, recursive delete | Reclassify `DESTRUCTIVE_EXCLUDED` |
| Placeholder smuggled in | Unresolved marker inside a command | Resolve or mark the row blocked |
| Interactive runner as a gate | Watch mode or dev server listed as a check | Reclassify `WATCH` with port and shutdown |
| Secret value inlined | Literal credential written into the matrix | Remove it; name the variable, never the value |
| Missing prerequisite | CI-only container or absent binary | `BLOCKED_MISSING_PREREQ` or `BLOCKED_MISSING_TOOLING` |
| Cross-stack substitution | Python results offered for an unmapped Rust obligation | Tag `PARTIAL_SUBSTITUTE`, scope it explicitly |

The full severity model, anti-patterns, edge cases, and acceptance rules live in
`references/binding-matrix-rubric.md`.

## Output Contract

Deliver a Markdown document containing:

- **Verification Binding Matrix** — one table row per obligation with columns: obligation, command,
  working directory, source, exit contract, status.
- **Execution order** — fast to slow, with concurrency and port-contention notes.
- **Prerequisites and missing tooling** — each blocked row, with the prerequisite named and no secret values.
- **Local run status** — tagged `[VERIFIED-LOCAL-RUN]` or `[UNVERIFIED-LOCAL-RUN]`.
- **Gaps** — every `UNMAPPED` or `PARTIAL_SUBSTITUTE` row, with the sources inspected listed.

Evidence classes are mandatory on every row. No row may carry two classes.

## Verification Before Finishing

Run the deterministic auditor over the finished matrix:

```text
python scripts/audit_binding_matrix.py deliverable-matrix.md --format text --dry-run
```

Acceptance is exit code 0 with zero BLOCKER findings. Exit code 1 means the deliverable is
rejected, and the printed BLOCKER codes identify what to fix: placeholder text, missing heading,
missing evidence class, missing provenance, missing exit contract, destructive command mapped as
verification, interactive command mapped as a gate, inlined secret, or an unmapped row lacking
candidate sources.

Confirm the rubric constraints were applied by re-reading `references/binding-matrix-rubric.md`
and checking each row against its required-row contract.

Fixture behaviour for calibration: `fixtures/matrix-good.md` audits clean at exit 0;
`fixtures/matrix-bad.md` fails at exit 1 with destructive, placeholder, and secret findings.

## STOP / Escalate

- **STOP** before writing any target, script name, or flag that no cited project file contains.
- **STOP** if the package-manager binary or required toolchain is absent locally; report
  `BLOCKED_MISSING_TOOLING` with the prerequisite to install through an official channel.
- **Never** map deploy, database-reset, or artifact-deletion targets as verification, and never
  execute them to "confirm production works".
- **ESCALATE** when the canonical check runs only inside a service container or secret-bearing
  CI environment unavailable locally.
- Emission form when halting: `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>`.

## Degraded-mode fallback

- If commands cannot be executed in the current environment, still deliver the matrix and tag it
  `[UNVERIFIED-LOCAL-RUN]`; never claim a green run that did not happen.
- If a prerequisite is unknown, name the prerequisite gap rather than assuming it is satisfied.
  Secrets are referenced by variable name only; values are never read, printed, or written.
- In a monorepo with several package managers, resolve one package manager per package from its
  lockfile and never mix commands across package boundaries.
- After context compaction or session resume, re-read the active obligation list and the saved
  matrix, then re-audit with `scripts/audit_binding_matrix.py` before amending any finding.
