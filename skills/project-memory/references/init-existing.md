# Mode 2 — Existing repository onboarding

## Stage 1 — Read-only survey

List known rule entry points, relevant worktree paths and necessary build/CI
configs first. Inspect only those items, including relevant untracked paths.
Use `.agents/` and `.codex/` only to locate applicable rules. Skip private
sessions, unrelated drafts and credentials. Limit history to 20 recent
commits. Report sparse or missing history. Inspect a specific stash only
when a concrete lead warrants it. Skip tests, hooks, installers, project
commands, checker runs and client experiments.

Present a short proposal and wait for explicit approval.

1. Identify real build and verification procedures. Tag discovered commands
   `[from-config-unverified]`, planned procedures `[planned-unverified]` and
   evidenced runs `[verified-in:<env>, ref:<subject/evidence>]`. If verification
   is manual, GUI-only or missing, state the inspected scope.
2. List rule entry points with static UTF-8 byte estimates. Flag empty
   overrides, competing rules and possible duplicate loads across clients.
3. Report only evidenced boundaries and non-obvious constraints. Mark
   business restrictions, protected legacy areas, external dependencies
   and ADR approval procedures `待确认` where material and unknown.
4. Start with root `AGENTS.md`. For “这个项目帮我记进度”, recommend local
   `on-progress` in Git unless existing policy or preferences differ.
   Confirm timing, writer assignment and the worktree pointer together.
   Keep the team's single task authority (or `none`) and actual lookup.
   Walk through a sample without assuming an Issue or PR number.
5. List each proposed ignore rule, local writer, project skill copy or
   compatibility edit for active clients. Propose `docs/ARCHITECTURE.md`
   only with a real reader. Skip progress files and task indexes.

## Stage 2 — Apply approved changes

Adapt [the template](../assets/agents-template.md) to root `AGENTS.md`.
Keep applicable existing rules, fill the routing fields and omit unused
pointers and comments. For local handoff, verify ignore and tracking status.
Leave `current.json` creation to the first successful active checkpoint.
If approved, copy the complete `handoff/` folder with its writer. Skill
distribution alone never transfers task notes, code or data.

Only modify `CLAUDE.md` or `.cursor/rules/` for identified consumers and
approved changes. Preserve client-specific semantics and use verifiable
one-way pointers to shared rules.

Separate completed static checks from pending verification commands and
the three client routes in the main skill. State unresolved prerequisites.
