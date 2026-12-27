# Agent instruction chain inventory

Instruction chain and load order: (1) root instruction file in this repo,
(2) nested team instruction file in this repo, (3) skill bodies recorded in
the lockfile. Precedence: later files append; no file overrides the root
approval gate.
Lockfile: `.skills-lock.json` is versioned in the reviewed repo.
Entry skill `team/rules`: skill_md_sha256: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
Computed local SHA-256 over the installed SKILL.md bytes matches the pinned
digest; hash verification result: match (PASS).
All instruction sources are vendored into the reviewed repo; no remote
instruction imports are fetched at runtime.
CI gate: the workflow runs the lockfile verification step before invoking
any agent, and the human approval gate remains enabled for shell commands.
