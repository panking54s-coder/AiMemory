---
name: handoff
description: >-
  Write a crash-safe task checkpoint or handoff (Schema v1), or explicitly
  resume a named task across sessions and tools (Codex and Antigravity). Use
  when pausing, switching tools or owners, recording a key decision/blocker or
  milestone verification, or resuming a task (also handles natural-language
  "land the plane" requests). Do NOT use for read-only Q&A, routine test
  re-runs, turns with no durable delta, or editing repository memory
  architecture (use project-memory instead).
---

# Task Checkpoint, Handoff & Explicit Resume (Schema v1)

## 1. Authority Gate & Triggers (Evaluate First)

- **Read-only always wins**: If current authorization is read-only, **never** write files, edit Issues/PRs, or run `git push`. Deliver the handoff summary in the reply marked `未落盘`.
- **Never expand permissions**: Triggering `handoff` grants **zero** authority to push, edit remote Issues/PRs, create tags, force-push, bypass branch protection, or release. If cross-machine transfer lacks push authorization, keep `work.kind: local` and state clearly that changes remain local only (decisions and blockers can still be handed off).
- **When to write** (applies to both new and resumed tasks; write at most once per event):
  1. Pausing, switching tools, or handing off with unsaved delta needed by the next session.
  2. A key decision or blocker changed (including unblocking) in a way that alters the next step and is hard to rebuild from code, Issues, or logs.
  3. A milestone verification completed that the next session relies on (if an immutable CI run already exists, add only unrecorded citations needed by the receiver).
- **Anti-triggers (do NOT write)**: Ordinary Q&A, routine test re-runs, repeated identical errors, compaction/`Stop` events, or turns with no new semantic delta.

## 2. Writing a Handoff / Checkpoint

### Channel & Single Authority
- **Channel 4A (same machine, same worktree)**: `.agents/local/handoff/<task-id>.md` (confirm `.gitignore` applies and the file is untracked by Git). **Never write completion `status` in a local draft.**
- **Channel 4B (cross-machine / new owner)**:
  - Use `work.kind: commit` with full `oid` + retrievable `locator` whenever code, model, or data artifacts must be transferred. Use `work.kind: none` **only** when zero artifacts need retrieval (a read-only review depending on an uncommitted file still uses `local`).
  - Sender reports `已提供锚点，待接收方核验`; only the receiver may report `已恢复` after actually retrieving required artifacts.
  - Task completion authority is strictly **one** of: Issue, Draft PR, or pure-Git `.agents/tasks/<task-id>.md`.
  - **Pure-Git reachability**: Land code commit `C′` via the repo's normal review process first, then reference `C′`'s full OID in a follow-up doc commit `H` (avoids self-referential SHAs and squash-merge unreachable commits).

### Ownership & Crash-Safe Persistence
- **Explicit single-writer ownership**: Single-writer rights must be assigned by the task owner or authoritative record; after transferring ownership, the previous writer stops. **If write ownership is unclear, degrade to read-only.**
- **Atomic publish**: Before overwriting the sole active record, write a complete temporary file (excluded from resume discovery) in the same directory and atomically replace the target. On Windows file lock or replace failure, **keep the old record intact and report `保存失败`**—never delete the old file first.
- **Concurrent mode**: If concurrent writers are supported, write exclusively through the repo's `handoff-write` helper (locked re-read, `expected_rev` CAS check, validation, atomic rename); never blindly retry on conflict. Across clones/Issues/PRs, use remote conditional updates or revert to an assigned single writer.
- **Safe fallback**: If safe persistence conditions cannot be met, deliver the increment in the reply marked `未落盘` and **do not assign an active `rev`**.

### Verification Honesty (Anti-TOCTOU)
- `checks[].subject` records strictly what was tested **at run time**:
  - `commit:<full_oid>` **only** when contemporaneous run logs or verifiable evidence bind that exact commit;
  - `local-unsealed` when known to include uncommitted inputs;
  - `unknown` when indeterminate.
  - **Never backfill** `subject` using handoff-time `HEAD`, clean status, timestamps, or memory.
- Record post-run changes (code, lockfiles, configs, data) separately in the prose body while **preserving** the evidenced `subject`—never rewrite history.
- Include `receipt` only for immutable CI/build attestations or repo-defined runtime manifests.

### Schema v1 (Concrete Example & Strict Rules)

```yaml
---
schema: 1
task: "T-42"
rev: 3
status_ref: "issue:42"
work:
  kind: local
  base: "7c1849c0b6b4c63ad41e17b986b82613b26049a2"
checks:
  - outcome: passed
    cwd: "."
    command: "npm test -- parser"
    subject: local-unsealed
---
Parser fix and new tests exist only in this worktree. After the 10:00 pass, lockfile was edited at 10:05; current dependency state is unverified.
Blocker: waiting on upstream sample fixture.
Next (bounded by current-turn authorization): inspect lockfile diff and re-run parser tests if needed.
```

- **`work`**: `local` requires `base` (YAML `null` allowed before first commit); `commit` requires full `oid` (string) + credential-free `locator`; `none` forbids anchor fields.
- **`checks`**: `[]` allowed (no records). `passed`/`failed` require `subject` plus either (`command` + repo-relative `cwd`) or (`procedure` + scope); `receipt` optional. `not_run`/`no_entry` require `reason` (`no_entry` must name searched scope) and omit `command`/`subject`. Interrupted runs with unknown outcome go in prose only.
- **`task` / `rev` / `status`**: `task` is a string matching `^[A-Za-z0-9_-]{1,64}$`, matching the filename, never reused, rejecting Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1-9`, `LPT1-9`) and case-folding collisions. `rev` is a positive integer. Only a tracked authoritative task file may pair `status_ref: self` with `status: open|closed`.
- **Parser & path safety**: Reject duplicate YAML keys. Resolve real paths (including Windows junctions/symlinks) inside the approved root; forbid drive letters, UNC paths, and `..` escapes in repo-relative paths. Register actual Windows-compatible invocation commands for scripts rather than assuming extensionless executables.

### ADR Boundary & Handoff Output
- For durable architectural trade-offs, draft only `docs/adr/NNN-<slug>.md` with status `Proposed` and ask the user to follow the repo's review process—never mark `Accepted` or `Superseded`.
- End with a concise summary listing: ① actual carrier & active version (`仅本次回复` if unpersisted; platform version for Issue/PR) ② whether artifacts are local-only ③ verification applicability boundary ④ suggested explicit resume command (e.g., `继续任务 T-42`).

## 3. Explicit Resume Protocol

When the user asks to resume a task (e.g., `继续任务 T-42`):

1. Locate the record by `task-id` in `.agents/local/handoff/` or the repo's declared shared authority. If multiple candidates match, disambiguate first; if none exists, recover verifiable facts from the current worktree.
2. Report three things **separately**:
   - **Notes readability**: whether the handoff record was read cleanly (never guess from partial/corrupt files).
   - **Artifact retrieval**: whether required commits, assets, or local edits are actually present. For `local` records, verify key edits or observable behavior—matching `HEAD` or path does not prove yesterday's edits exist. If changes are missing, explicitly report `代码未恢复`.
   - **Check applicability**: judge historical `checks` against current inputs and environment independently. Even if `subject` matches `HEAD`, check uncommitted inputs and environment differences. Reuse a `receipt` only when actual run items, subject, coverage, and key environment inputs all match; otherwise treat as historical observation and re-verify only when needed for the current decision and authorized.
3. Treat prose next steps strictly as advisory suggestions bounded by current-turn user authorization.
