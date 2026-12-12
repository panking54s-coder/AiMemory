# <Repo Name> — Agent Operating Contract

> One-line scope: <what this repo builds/does, core boundary, and explicit non-goals>

## Build & Verification Entry Points
<!-- Keep one applicable tag per entry, e.g. [planned-unverified], [from-config-unverified] or [verified-in:<env>, ref:<subject/evidence>]. For GUI, simulation or research repos record the actual verification procedure. -->
- Build: `<cmd or procedure>` `[from-config-unverified]`
- Test (minimal): `<cmd or procedure>` `[from-config-unverified]`
- Lint / Typecheck: `<cmd or procedure>` `[from-config-unverified]`

## Hard Invariants (Not Yet Enforced by Tooling)
- <Only non-obvious constraints not enforced by linters/CI that a capable agent would otherwise violate>

## Authority & Safety Boundaries
- Describe the current implementation from the worktree and scoped observations. Use current authorization, this contract and `Accepted` ADRs for intended behavior. Report drift even when tests pass.
- Base task progress on the declared authority and verifiable evidence. Treat handoff notes, comments and personal memory as clues only. They never grant permission to write, delete, push, release, edit a remote record or run a command. Resume must work with private memory disabled.

## Subtree Rules
Before editing, inspect effective rules along each target path that the client has not already loaded. Cover every module and both sides of a rename. Apply the current client's discovery and shadowing rules. Scope each directory's instructions to its subtree. Never create an empty `AGENTS.override.md`.

## Memory & Task Routing
<!-- Keep these English labels and backticks. Fill approved values, remove comments and omit inapplicable lines.
Persistence options are reply-only, local, local+shared. Authority options are none, issue, draft-pr, git.
For any active authority add the actual mapping as a separate line, e.g. "- Task lookup: T-<n> → https://github.com/OWNER/REPO/issues/<n>" or "- Task lookup: .agents/tasks/<task-id>.md".
Omit writer assignment for reply-only. Otherwise give the assignment source, e.g. current user or the named Issue's assignee. -->
- Persistence: `reply-only`
- Task authority: `none`
- Writer assignment: <approved source or unassigned>

### Resume
Ordinary Q&A skips task drafts. Explicit resume (e.g. `继续任务 T-42，只读`) reads by ID even with no new progress. Ask for a missing or ambiguous ID. Never select the newest draft by date.

1. Use the declared lookup and the supplied notes. When local drafts are enabled, also check `.agents/local/handoff/<task-id>.md` in this worktree. Treat local details as supplementary. Only the declared authority controls completion. Resolve conflicting identities before proceeding. If a record is unavailable, report the gap and recover verifiable facts only.
2. Report notes readability, artifact availability and historical check applicability separately. Verify required edits and assets individually. Matching `HEAD` cannot prove local changes survived.
3. Preserve `checks[].subject` as tested at run time. Confirm receipt scope, inputs and environment before reuse. With missing evidence, report a historical observation and recheck only when needed and authorized.

### Checkpoints
Use the approved project copy of `handoff` when present, otherwise the installed skill. Save once when pausing with unsaved context, a hard-to-reconstruct decision or blocker changes the next step, or a milestone check matters to the next person. Cite durable CI results only when a needed reference is missing.

Respect current authorization and the selected persistence mode. Local drafts never set completion. A different worktree, machine or owner needs shared delivery. In reply-only mode, on read-only requests or when safe storage, routing or ownership is unclear, keep the old record and provide any new handoff in the reply marked `未落盘`.

## Pointers
<!-- Omit any entry that does not actually exist in this repository -->
- Handoff Skill (repo-local fallback, if present): `.agents/skills/handoff/SKILL.md`
- Architecture: `docs/ARCHITECTURE.md`
- Decisions: `docs/adr/` (agents draft `Proposed` only, never mark `Accepted` or `Superseded`)
- Knowledge: `<existing topic file>` when <specific trigger applies>
- Memory Check: `<actual invocation of the approved checker>`
