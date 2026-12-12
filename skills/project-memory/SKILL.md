---
name: project-memory
description: >-
  Set up or maintain AGENTS.md, task routing and reusable project knowledge
  for Codex and Antigravity. Use for project initialization, onboarding,
  rule migration or periodic review (初始化、接入、重构、整理记忆、沉淀经验).
  Use handoff for task checkpoints and explicit resume.
---

# Project Memory System Maintainer (v2.1)

Use the user's language. Keep the resident contract short. When approved project
and global copies of a skill coexist, use the approved project copy and its own
scripts together. Never assume two versions merge.

## Mode Routing (Load Only the Matching Reference)

| User Intent | Read Reference | Use Asset |
|---|---|---|
| New / empty project initialization | [references/init-new.md](references/init-new.md) | [assets/agents-template.md](assets/agents-template.md) |
| Existing repository first-time onboarding | [references/init-existing.md](references/init-existing.md) | [assets/agents-template.md](assets/agents-template.md) |
| Refactoring bloated / conflicting legacy rules | [references/migrate-legacy.md](references/migrate-legacy.md) | [assets/agents-template.md](assets/agents-template.md) |
| Consolidation, drift audit or extracting reusable lessons | [references/consolidate.md](references/consolidate.md) | — |

For a pause, checkpoint or explicit resume, route to `handoff`. A read-only
resume needs no new progress. If the skill is unavailable, use the project's
explicit resume rules and deliver any handoff in the reply marked `未落盘`.

## Shared Hard Invariants (Apply to All Modes)

1. Interview or audit read-only first. Present a scoped proposal and wait for explicit approval before writing, moving or deleting files. Apply only approved changes.
2. During Stage 1 inspect relevant paths and configs only. Avoid private runtime directories, unrelated task drafts and credentials. No project commands, tests, hooks, installers, logs, caches or temporary files. The sole execution exception is a vetted read-only checker in consolidation under its reference's conditions.
3. Keep root `AGENTS.md` near **4–6 KiB** or shorter and the deepest supported project rule chain within **12,288 UTF-8 bytes**, including real expansions and duplicate loads. Label static estimates separately from measurements. Omit empty sections and nonexistent pointers. Never create a companion `GEMINI.md` or empty `AGENTS.override.md`.
4. Add docs, skills or hooks only for an actual consumer. Never introduce a second progress file, task index or independent writer of completion status.
5. Use the worktree and scoped observations for implementation, current authorization and active contracts for intended behavior, and the task's authority plus evidence for progress. Report implementation drift even if tests pass. Agents draft `Proposed` ADRs only. The project's review process controls `Accepted` and `Superseded`.

## Persist the approved routing in root `AGENTS.md`

- Record `reply-only`, `local` or `local+shared`. Keep persistence separate from status authority. Record `none` if no status source exists. Otherwise select one of `issue`, `draft-pr` or `git` with the **actual** project and ID mapping. Require this mapping for `local+shared`. Never infer an Issue number just from a task name.
- Identify who assigns write ownership. If unclear, hand off in the reply only. Changing machine, worktree or owner requires a shared delivery path or an explicit reply with limitations.
- Before enabling local drafts, list any `.gitignore` change for approval. Verify the target is ignored and untracked before first use. Report tracked files without untracking them. Share the entire approved `handoff/` folder when a project copy is needed.

## Verify changed routes

Plan `root_start`, `subdir_start` and `root_cross_module_edit` per client. In authorized isolated runs, compare a harmless observable rule against a copy with that rule removed. Record client version, trust, CWD, rules observed and first relevant edit. Confirm target rules were obtained **before** editing from the root. Mark unobserved behavior `未证实`. For shared delivery, check a named task from a clean clone without local notes or private memory.
