---
name: project-memory
description: >-
  Initialize, onboard, migrate, or consolidate a repository's cross-tool agent
  memory system (AGENTS.md, docs/, skills) for OpenAI Codex and Google
  Antigravity. Use when setting up a new project's memory contract, onboarding
  an existing repo, refactoring bloated or conflicting agent rules, or running
  periodic memory consolidation. Do NOT use for daily task checkpoints,
  handoffs, or resuming an in-progress task (use the handoff skill instead).
---

# Project Memory System Maintainer (v2.0)

Maintain a lean, cross-tool repository memory system compatible with OpenAI Codex and Google Antigravity.

## Mode Routing (Load Only the Matching Reference)

| User Intent | Read Reference | Use Asset |
|---|---|---|
| New / empty project initialization | [references/init-new.md](references/init-new.md) | [assets/agents-template.md](assets/agents-template.md) |
| Existing repository first-time onboarding | [references/init-existing.md](references/init-existing.md) | [assets/agents-template.md](assets/agents-template.md) |
| Refactoring bloated / conflicting legacy rules | [references/migrate-legacy.md](references/migrate-legacy.md) | [assets/agents-template.md](assets/agents-template.md) |
| Periodic memory consolidation & drift audit | [references/consolidate.md](references/consolidate.md) | — |

If the user is pausing, switching tools, recording a task checkpoint, or resuming a task, stop and use the `handoff` skill instead.

## Shared Hard Invariants (Apply to All Modes)

1. **Two-Stage Gate**: Always finish Stage 1 (interview or read-only audit) and wait for explicit user approval before creating, modifying, or deleting any file.
2. **Stage-1 Read-Only Hygiene**: Never run project commands, tests, hooks, installers, or unvetted scripts during Stage 1, and never create logs, caches, or temp files. Restrict inspection to relevant rule entry points and configs—never recursively read private runtime directories, unrelated task drafts, or credentials.
3. **Budget & Reachability (V3)**:
   - Target root `AGENTS.md` at **4–6 KiB** (no minimum; empty/small projects can be much shorter). Omit empty sections and nonexistent pointers.
   - Keep the effective project rule chain on the deepest declared route within **12,288 B (UTF-8)**, counting selected files, expansions, and true double-loads. Distinguish static estimates from client measurements.
   - Maintain shared rules in `AGENTS.md` only—do **not** create `GEMINI.md` alongside `AGENTS.md`, and **never** create an empty `AGENTS.override.md` (it shadows `AGENTS.md` in Codex).
4. **Consumer-Driven Minimalism**: Do not create `progress.md`, `tasks/_index.md`, `docs/ARCHITECTURE.md`, `docs/adr/`, or Hooks unless a real consumer or operational trigger justifies them.
5. **Single Authoritative Status Source (V4)**: Never introduce a second file that independently mutates completion status for the same task (choose one of Issue, Draft PR, or pure-Git `.agents/tasks/<task-id>.md`).
6. **Three-Way Question-Scoped Authority**:
   - Current implementation → current worktree + scoped observation.
   - Intended behavior → current user authorization + `AGENTS.md` + `Accepted` ADRs (report drift; never let passing tests erase contracts).
   - Task progress → authoritative task record + verifiable evidence.
7. **ADR Governance**: Agents may only draft `Proposed` ADRs; never unilaterally mark ADRs `Accepted` or `Superseded`.
8. **`.gitignore` Safety**: Before enabling `.agents/local/` for local handoffs, list `.gitignore` changes in the approval checklist, verify the ignore rule applies to the target, and confirm the target is not already tracked by Git (if tracked, report it—never untrack automatically).
