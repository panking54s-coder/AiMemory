# Mode 1 — New or empty project

Use this mode when initializing a brand-new or empty repository. Keep Day-0 output minimal so premature docs do not rot before code exists.

## Stage 1 — Focused interview

Ask only unanswered questions in one short turn. Cover up to five topics that affect the first milestone or engineering contract.

1. **Core goal & first verifiable milestone** (including explicit non-goals).
2. **Tech stack, runtime environment, and irreplaceable external dependencies**.
3. **Hard engineering invariants or explicitly rejected approaches** not yet enforced by linters/CI.
4. **Expected minimal build/verification entry point** (for pure research, GUI, simulation, or doc repos, capture the actual verification procedure instead of fabricating shell commands).
5. **First task and handoff preferences**. For “这个项目帮我记进度” in a Git worktree recommend local checkpoints on meaningful progress. Offer on-request saving or replies only when preferred. For shared tasks confirm the project's existing lookup. The user need not invent task IDs.

List proposed files and routing decisions. Include any ignore rule, skill copy, assigned writer, timing and the worktree pointer. Wait for explicit approval before writing any file.

## Stage 2 — Minimal approved changes

1. By default create **only** root `AGENTS.md` adapted from [the template](../assets/agents-template.md).
   - Keep it lean (an empty project can be well under 4 KiB). Omit empty sections and never list nonexistent files under `Pointers`.
   - Tag all planned commands/procedures that have not been run yet as `[planned-unverified]`.
   - Include the three authority boundaries, permission isolation, subtree lookup and explicit resume. Fill the approved routing fields. Start with `reply-only` and `none` when no persistent handoff or status source has been selected. Remove generation comments and unused fields.
2. Defer architecture docs, ADRs, knowledge files, progress files and task indexes until needed. Never bootstrap a parallel client rules file.
3. For approved local handoff, apply the ignore and tracking checks in the main skill. If Git or a safe writer is unavailable, report the limitation and hand off by reply until prerequisites are met. Do not initialize Git or upload anything by implication.
4. No placeholder tasks or pointers. After a successful first checkpoint with a valid pointer, suggest “下次说‘接着来’就行。” For reply-only delivery, remind the user to bring the summary.
