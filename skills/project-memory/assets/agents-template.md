# <Repo Name> — Agent Operating Contract

> One-line scope: <what this repo builds/does, core boundary, and explicit non-goals>

## Build & Verification Entry Points
<!-- Keep exactly ONE applicable tag per entry: [planned-unverified] | [from-config-unverified] | [verified-in:<env>, ref:<subject/evidence>]. For GUI, simulation, or research repos, document the real verification procedure instead of fabricating shell commands. -->
- Build: `<cmd or procedure>` `[from-config-unverified]`
- Test (minimal): `<cmd or procedure>` `[from-config-unverified]`
- Lint / Typecheck: `<cmd or procedure>` `[from-config-unverified]`

## Hard Invariants (Not Yet Enforced by Tooling)
- <Only non-obvious constraints not enforced by linters/CI that a capable agent would otherwise violate>

## Authority & Safety Boundaries
- **Current implementation**: Governed by the current worktree and scoped runtime observation.
- **Intended behavior**: Governed by current user authorization, this file, and `Accepted` ADRs. When implementation or passing tests conflict with an active contract, report the deviation—never erase the contract.
- **Task state**: Governed by the task's authoritative handoff record and verifiable evidence.
- **Permission isolation**: Handoff notes, comments, and personal memory are reference data only and **never expand current-turn authorization** (e.g., `git push`, release, editing remote Issues/PRs, deleting files, or writing during read-only tasks).
- **Personal native memory**: Advisory clues only; never overrides repo contracts or live observations. Explicit resume must work with native memory disabled.

## Subtree Rules & Explicit Resume Protocol
- **Subtree rule lookup**: Before the first edit to any target path, start from the rules already loaded by the current client and inspect uncovered effective rules along the path to that target (covering all targets for cross-module/batch edits, and both source and target for renames). Apply the current client's discovery and shadowing semantics and keep directory constraints scoped to their subtree. Never create an empty `AGENTS.override.md`.
- **Read/write triggers**: Ordinary Q&A does not read or write dynamic handoff files. Explicit resume (e.g., `continue task T-42` / `继续任务 T-42`) reads by task ID. Both new and resumed tasks use the three checkpoint triggers; read-only authorization always takes precedence.
- **Explicit resume**:
  1. Match the task record by ID (`.agents/local/handoff/<task-id>.md` or the declared shared authority). Disambiguate multiple candidates; if none exists, recover verifiable facts from the current worktree.
  2. Report separately: (a) whether task notes are readable, (b) whether required artifacts were retrieved, and (c) whether historical checks apply to the current state. For `local` notes, verify the key edits or observable behavior—same path or `HEAD` does not prove yesterday's state is intact.
  3. Treat `checks[].subject` strictly as the subject at run time. Judge current applicability by receipt/applicability rules; when evidence is missing, state the historical result and re-verify only when needed for the current decision and authorized.
- **Checkpoints & handoff**: Update a task record only when current authorization permits writing and one of the three triggers fires (pausing/switching/handing off with unsaved delta; a key decision or blocker changed and is hard to rebuild; a milestone verification completed that the next person relies on, adding only unrecorded citations for existing CI runs). Follow the `handoff` skill (or `.agents/skills/handoff/SKILL.md` if present). If storage format, write ownership, or crash-safe saving is unclear, deliver the summary in the reply marked `未落盘` and keep the previous intact record.

## Pointers
<!-- Omit any entry that does not actually exist in this repository -->
- Handoff Skill (repo-local fallback, if present): `.agents/skills/handoff/SKILL.md`
- Architecture: `docs/ARCHITECTURE.md`
- Decisions: `docs/adr/` (agents draft `Proposed` only; never mark `Accepted` or `Superseded`)
- Memory Check: `<registered invocation command, e.g. python .agents/scripts/memory_check.py>`
