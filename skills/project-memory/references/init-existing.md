# Mode 2: Existing Repository First-Time Onboarding

Use this mode when adding the v2.0 memory system to a repository that already has code, configs, or partial instructions.

## Stage 1: Read-Only Survey (Strict No-Write, No-Exec Gate)

First list known rule entry points, relevant working-tree paths, and necessary build/CI configs, then read only onboarding-relevant content:
- Treat `.agents/` and `.codex/` as locator scopes only—**do not recursively read private sessions, unrelated task drafts, or credentials**.
- For untracked files, inspect only paths relevant to onboarding.
- Reference at most the last 20 commits from `git log` (if non-Git or history is sparse, state that honestly). Inspect a specific `git stash` only if an explicit clue points to stashed work.
- **Do not run** project commands, tests, hooks, installers, or client canaries, and **do not create** logs, caches, or temp files.

Present a concise report and **pause for approval**:

1. **Build & Verification Entry Points**: Tag each item as `[from-config-unverified]`, `[verified-in:<env>]` (only if existing run evidence was observed), or `[unverified]`. Never claim tests pass solely because a test script exists. If no test entry exists or verification is GUI/manual, state the exact scope inspected.
2. **Existing Rules & V3 Risks**: List known rule files with static UTF-8 byte estimates (explicitly labeled as static estimates, not client measurements). Flag any empty `AGENTS.override.md` shadowing, `AGENTS.md` + `GEMINI.md` coexistence (double-load risk), or conflicting client rule files.
3. **Verified Boundaries & Hard Invariants**: Only list boundaries and invariants directly evidenced by code or CI (omit directory trees and generic framework knowledge).
4. **Minimal Creation Proposal**:
   - Minimum baseline: root `AGENTS.md`.
   - Propose `docs/ARCHITECTURE.md` only if there is an actual long-term architecture reader. Do not propose `progress.md` or `tasks/_index.md`.
   - Ask the user to confirm the single authoritative task status source (existing Issue tracker, Draft PR, or pure-Git `.agents/tasks/`).
   - Explicitly list any proposed `.gitignore` edit, repo-local `handoff` skill copy (if cross-machine/team use is needed), or compatibility edits to other client files (`CLAUDE.md`, `.cursor/rules/`) in the approval checklist.
5. **Hidden Gaps `[待确认]`**: List business red lines, untouchable legacy modules, external state dependencies, and the team's existing ADR approval process that cannot be inferred from code.

## Stage 2: Apply Approved Changes Only

1. Create/update root `AGENTS.md` from `../assets/agents-template.md` (target 4–6 KiB; deepest declared route effective chain ≤ 12,288 B; omit empty sections and nonexistent pointers; do not create `GEMINI.md`).
2. If local handoff is approved: update `.gitignore` per the approved checklist, verifying the ignore rule takes effect and the target is untracked (if already tracked, report without untracking). Copy a repo-local `handoff` skill only if approved for cross-machine/team sharing.
3. Modify `CLAUDE.md` / `.cursor/rules/` **only if explicitly listed in the approved checklist and actual consumers were identified**—preserve client-specific semantics and turn shared rules into verifiable single-direction pointers.
4. Deliver a closing checklist separating: (a) static checks actually executed, and (b) pending manual command verifications and three-route canary tests (`root_start`, `subdir_start`, `root_cross_module_edit`)—never present a test plan as completed route verification.
