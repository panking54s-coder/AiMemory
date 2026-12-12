---
name: project-memory
description: >-
  Set up project memory (这个项目帮我记进度), explain it (记忆功能忘了怎么用),
  or remember a lasting rule or correction (记住这个、以后都这样、这坑别再踩了、
  之前的规则改了). Maintain AGENTS.md and project knowledge for Codex and
  Antigravity (接入、迁移、整理项目记忆). Use handoff for session progress and resume.
---

# Project Memory System Maintainer (v2.2)

Use the user's language. Keep the resident contract short. When approved project
and global copies of a skill coexist, use the approved project copy and its own
scripts together. Never assume two versions merge.

## Understand the user's intent

Use the current conversation. No command, skill name or task number is required.
An example, quotation or question about how memory works is not a request to
save. Honor “别记这次” and read-only scope even when automatic checkpoints are on.

- For “忘了怎么用” about project memory, answer in one sentence without
  opening files, requesting an ID or saving anything. For example,
  “直接告诉我想记住什么，回来时说‘接着来’就行，我会说明有没有存下来。”
- “这个项目帮我记进度” → propose one-time setup for a new or existing project.
  For a Git worktree recommend local `on-progress` with one assigned writer.
  Preserve approved choices and offer a narrow update for missing settings.
- For “记住这个” or “以后都这样”, resolve the specific point from context.
  Use a focused review for a reusable project rule, correction or lesson.
  If two meanings are plausible, ask one concrete question in the user's words.
- For progress, a pause, “处理一下记忆” at session end or a request to continue,
  use `handoff` once. It can pass back durable candidates for focused review.
  Review those candidates only, without calling it again or duplicating the
  checkpoint. If unavailable, use the project resume rules or give the handoff
  in the reply marked `未落盘`.

## Mode Routing (Load Only the Matching Reference)

| User Intent | Read Reference | Use Asset |
|---|---|---|
| New / empty project initialization | [references/init-new.md](references/init-new.md) | [assets/agents-template.md](assets/agents-template.md) |
| Existing repository first-time onboarding | [references/init-existing.md](references/init-existing.md) | [assets/agents-template.md](assets/agents-template.md) |
| Refactoring bloated / conflicting legacy rules | [references/migrate-legacy.md](references/migrate-legacy.md) | [assets/agents-template.md](assets/agents-template.md) |
| Consolidation, drift audit or extracting reusable lessons | [references/consolidate.md](references/consolidate.md) | — |

## Shared Hard Invariants (Apply to All Modes)

1. Interview or audit read-only first. Present a scoped proposal and wait for explicit approval before writing, moving or deleting files. Apply only approved changes.
2. During Stage 1 inspect relevant paths and configs only. Avoid private runtime directories, unrelated task drafts and credentials. No project commands, tests, hooks, installers, logs, caches or temporary files. The sole execution exception is a vetted read-only checker in consolidation under its reference's conditions.
3. Keep root `AGENTS.md` near **4–6 KiB** or shorter and the deepest supported project rule chain within **12,288 UTF-8 bytes**, including real expansions and duplicate loads. Label static estimates separately from measurements. Omit empty sections and nonexistent pointers. Never create a companion `GEMINI.md` or empty `AGENTS.override.md`.
4. Add docs, skills or hooks only for an actual consumer. Never introduce a second progress file, task index or independent writer of completion status.
5. Use the worktree and scoped observations for implementation, current authorization and active contracts for intended behavior, and the task's authority plus evidence for progress. Report implementation drift even if tests pass. Agents draft `Proposed` ADRs only. The project's review process controls `Accepted` and `Superseded`.

## Persist the approved routing in root `AGENTS.md`

- Record `reply-only`, `local` or `local+shared`. Keep persistence separate from status authority. Record `none` if no status source exists. Otherwise select one of `issue`, `draft-pr` or `git` with the **actual** project and ID mapping. Require this mapping for `local+shared`. Never infer an Issue number just from a task name.
- For local storage, confirm the assigned writer and preferred timing once
  during setup. Offer meaningful progress checkpoints (`on-progress`) or
  saves only on request (`on-request`). Never infer permission from silence.
  This choice covers only local checkpoints and their worktree pointer.
  Changes to shared rules or knowledge still require the proposal above.
- List any `.gitignore` change for approval. Verify that `.agents/local/`
  covers the note, `current.json`, locks and temporary files and that targets
  are untracked. Report tracked files without untracking them. Share the
  complete approved `handoff/` folder when a project copy is needed.
- Changing machine, worktree or owner requires shared delivery or an explicit
  reply with limitations. A local pointer does not follow a clone.

## Verify changed routes

Plan `root_start`, `subdir_start` and `root_cross_module_edit` per client. In authorized isolated runs, compare a harmless observable rule against a copy with that rule removed. Record client version, trust, CWD, rules observed and first relevant edit. Confirm target rules were obtained **before** editing from the root. Mark unobserved behavior `未证实`. For shared delivery, check a named task from a clean clone without local notes or private memory.
