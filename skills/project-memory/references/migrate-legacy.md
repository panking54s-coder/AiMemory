# Mode 3 — Legacy memory audit and migration

## Stage 1 — Read-only audit

Inventory supported clients, active rule files and legacy memory locations.
Inspect only relevant material, excluding private sessions, unrelated drafts
and credentials. Treat up to 30 recent commits as clues.

1. Estimate effective UTF-8 bytes by client for `root_start`, `subdir_start`
   and `root_cross_module_edit`. Flag routes over 12,288 bytes, empty
   overrides, broken or cyclic includes and possible double loads. Count
   duplicate bytes only when actual selection and expansion support it.
2. Identify every source able to change completion independently. Separate
   read-only mirrors carrying the authority and version. Map old IDs to the
   actual project, tracker or Git path. Preserve deliberate reply-only
   policies. Record local-only changes and writer assignment separately.
   Preserve explicit timing choices. Propose `on-progress` only when
   suitable, without implicitly opting anyone in. Do not infer the active
   task from file dates or completion from a draft.
3. Compare commands, paths and architecture claims with code and CI.
   Distinguish stale docs from implementation drift. If ambiguous, retain
   the contract and mark `待裁定`.
4. For each file propose retaining, slimming, merging, archiving or deleting
   it. Identify the consumer of each unique entry point, constraint or
   rationale before moving it. Include a projected root byte count.
   - Remove filler only after checking for consumers.
   - Move recurring multi-step procedures to appropriate skills.
   - Keep stable boundaries with architecture docs. Draft major decisions
     as `Proposed` ADRs. Leave acceptance and supersession to the team.
   - For a concrete reusable lesson consult [knowledge promotion](knowledge-promotion.md).
   - Keep a rule until the proposed linter or CI replacement actually enforces it.
5. Preserve unique `CLAUDE.md` and `.cursor/rules/` behavior. Use verifiable
   one-way pointers for common rules. Check for hardcoded
   `$land-the-plane` calls before aliasing that name to `handoff`. Avoid
   duplicate skills.

Present the migration map and wait for explicit approval.

## Stage 2 — Execute approved migration

Verify consumers can locate replacement rules before removing old entries.
Protect unrelated uncommitted work. Creating a branch alone does not
safeguard dirty files.

Adapt [the template](../assets/agents-template.md) using approved routing
and existing IDs. Keep each retained pitfall traceable. Confirm one
representative task can still be located. Distinguish static mapping from
actual remote retrieval. Never silently overwrite active records. For a
legacy draft without a valid pointer, resolve its identity with the user
once. Set the pointer on the next approved save of that task.

Report before/after route budgets, checks actually performed, remaining
manual checks and the three-route comparison plan from the main skill.
