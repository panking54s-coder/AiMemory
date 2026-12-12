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
Omit timing and assignment for reply-only. For local storage choose on-request or
on-progress as approved and identify who assigns one writer. -->
- Persistence: `reply-only`
- Task authority: `none`
- Local checkpoints: `on-request`
- Writer assignment: <approved source or unassigned>

### Everyday language
Use intent and context. Never require special words or a task number. Questions about memory, examples and quoted notes do not trigger a save. Ordinary Q&A skips drafts. Respect “不用记” and read-only requests.

- “忘了怎么用” about memory → answer in one sentence, without opening drafts. “这个项目帮我记进度” → use `project-memory` to propose any missing setup.
- “以后都这样” or “这坑别再踩了” → propose the specific rule or lesson through `project-memory`. Obtain approval before editing lasting guidance.
- “先到这” or “处理一下记忆” → use `handoff` once with the checkpoint policy below, then propose any durable lessons separately. Ending a conversation never closes a task.
- “接着来” or “上次到哪了” → continue the current conversation when clear. For cross-session work use the resume steps. A recap alone is read-only.

### Resume
1. Prefer an explicit ID or link, then a uniquely identified task in the conversation. Otherwise, with local storage enabled, use the approved `handoff` helper's read-only `--current` to validate `.agents/local/current.json` against the named local note. If uncertain, ask one question about the work itself. Never scan drafts or pick the newest file.
2. Use supplied notes and the declared lookup. Local `.agents/local/handoff/<task-id>.md` adds worktree details only. The declared authority alone controls completion. Report gaps and recover verifiable facts only.
3. Report notes readability, artifact availability and historical check applicability separately. Verify required edits and assets individually. Matching `HEAD` cannot prove local changes survived.
4. Preserve `checks[].subject` as tested at run time. Confirm receipt scope, inputs and environment before reuse. With missing evidence, report a historical observation and recheck only when needed and authorized.

### Checkpoints
Use the approved project copy of `handoff` when present, otherwise the installed skill. With `on-progress`, save useful changes once at milestones, when a decision or blocker changes the next step, or on pause. Pass `--auto` for these implicit saves. With `on-request` or no timing choice, require a clear save request. A pause alone is insufficient in that mode. Skip unchanged notes.

Only the assigned writer may save within current authorization. For a new local-only task let `--new` allocate an ID. Use `--set-current` when saving the active task. The pointer holds only `active_task` and `rev`. A different worktree, machine or owner needs shared delivery. With `reply-only`, read-only or unclear permissions or storage, keep the old record and label any unsaved handoff `未落盘`.

At wrap-up, report the actual result and give one natural next step in the user's language. Avoid command menus.

## Pointers
<!-- Omit any entry that does not actually exist in this repository -->
- Handoff Skill (repo-local fallback, if present): `.agents/skills/handoff/SKILL.md`
- Architecture: `docs/ARCHITECTURE.md`
- Decisions: `docs/adr/` (agents draft `Proposed` only, never mark `Accepted` or `Superseded`)
- Knowledge: `<existing topic file>` when <specific trigger applies>
- Memory Check: `<actual invocation of the approved checker>`
