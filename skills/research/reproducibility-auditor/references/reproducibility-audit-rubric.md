# Reproducibility Audit Rubric

Severity-graded rubric for auditing a supplied reproduction package: static, evidence-bounded review of artifacts the requester already holds. It never authorizes a rerun, a cleanup, a code fix, or a certificate of computational reproducibility.

## Contents

- Severity scale
- Dimensions 1-5 (inventory, provenance, environment, seeds, commands)
- Verdict mapping
- Anti-patterns
- Quality checklist
- Edge cases

## Severity scale

- **BLOCKER** - the package cannot support its reproducibility claim on this dimension at all, and no supplied artifact can be read as a substitute. Forces a stage verdict of `unsupported` or `unverified`.
- **WARN** - a real gap that narrows what can be claimed but leaves part of the stage verifiable (e.g. one of two entry points unpinned). Forces at best `partially supported`.
- **INFO** - hygiene or portability observation with no effect on the current claim. Record it; do not let it inflate the verdict.

## Dimension 1: Inventory and traceability

Each claimed stage needs an input, a producing command, and a named output. Filenames alone never prove a stage existed.

- BLOCKER: a claimed output has no producing command anywhere in the package.
- BLOCKER: a listed input does not exist in the package and is not marked as external or access-restricted.
- WARN: an intermediate artifact is referenced by a later step but never declared or produced.

## Dimension 2: Data provenance and access

Provenance means source identity (URL, accession, DOI, vendor), version or snapshot date, checksum where supplied, and any license or access restriction stated in the package.

- BLOCKER: provenance is only a vague phrase ("downloaded from source", "internal data") with no identifiable source.
- BLOCKER: raw input is access-restricted or absent and no derived dataset with checksum is supplied; then only downstream stages may be audited.
- WARN: source is identifiable but unversioned, so the exact snapshot cannot be recovered.
- WARN: a stated restriction is described but lawful access or an approval record is not supplied.
- INFO: checksum present but its algorithm is unstated.

## Dimension 3: Environment and dependencies

- BLOCKER: no environment specification of any kind, and no dependency list, for a pipeline that obviously needs one.
- BLOCKER: two supplied artifacts state incompatible environments (README says one interpreter, lock file another) and neither is designated authoritative.
- WARN: dependencies listed without versions.
- WARN: an interpreter version is declared but does not match the lock file, or vice versa.
- INFO: versions pinned but no lock file, so transitive resolution is unpinned.

## Dimension 4: Randomness and seeds

- BLOCKER: a stochastic step (split, initialization, sampling, augmentation) has no recorded seed or seeding procedure.
- WARN: a seed is recorded but only one RNG is seeded while the code path uses several.
- WARN: hardware- or thread-dependent nondeterminism (GPU kernels, parallel reduction order, hash ordering) is unaddressed.
- INFO: theoretical nondeterminism noted where the code path never reaches it.

## Dimension 5: Commands and outputs

- BLOCKER: the entry-point command does not exist in the package, or reads a file that is not supplied.
- WARN: the command depends on an unstated working directory or absolute path.
- WARN: the declared output is described but not present, and no log documents it.
- INFO: commands supplied only as prose with no runnable form.

## Verdict mapping

- `supported`: instrumented BLOCKER = 0, WARN = 0 for that stage, and every artifact needed for a rerun is supplied.
- `partially supported`: no unresolved BLOCKER, at least one WARN, and the narrow claim that survives is stated explicitly.
- `unsupported`: an unresolved BLOCKER contradicts the claim being made.
- `unverified`: evidence is too thin to grade (no command, no environment, no provenance); never upgrade this to "supported" by inference.
- A prior supplied log is evidence that one run happened somewhere. It is never fresh rerun evidence.

## Anti-patterns

- Filling a missing value from convention ("pandas is always pinned at 2.x") instead of marking it missing.
- Rewriting the verdict upward because the prose is confident or the paper is published.
- Inferring a workflow from file names (`train.py` therefore a training stage) with no command.
- Reporting "reproducible" for a package whose only evidence is a screenshot, a figure, or a summary table.
- Remediation advice that silently assumes the missing artifact exists.
- Treating access restriction as a defect of the authors when the package states it lawfully.

## Quality checklist

- [ ] Every claimed stage appears exactly once in the traceability table with an input, command, and output state.
- [ ] Every finding cites the supplying artifact by path plus a quote, or explicitly names the absent item.
- [ ] Every BLOCKER maps to a stage verdict and to the minimum evidence that would clear it.
- [ ] The limits statement says plainly that no fresh rerun was performed.
- [ ] Nothing in the report asserts a numerical result that appears in no supplied artifact.
- [ ] Access, license, and checksum claims are quoted from the package, not paraphrased into a stronger form.

## Edge cases

- **Derived dataset only, raw data restricted**: grade downstream stages normally; mark the raw-to-derived step `unverified`, not `unsupported`.
- **Notebook-only package**: outputs embedded in the notebook count as declared outputs, but execution order and hidden state must be flagged.
- **Container supplied but untested**: supports environment claims, proves nothing about execution; keep `partially supported`.
- **Conflicting versions across two docs**: report the conflict itself as the BLOCKER, not a guessed resolution.
- **Determinism claimed but seeding happens at module import**: WARN for hidden mutable state.
- **Multi-repository pipeline**: audit each repository boundary; an unnamed missing sibling is `unverified`.
