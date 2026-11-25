# Mode 3: Legacy Memory Audit & Consumer-Safe Migration

Use this mode when an existing repo has bloated, duplicated, or conflicting agent rule files (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, `memory-bank/`, etc.).

## Stage 1: Full Read-Only Audit (Pause for Approval)

Inventory declared clients and known rule entry points first, then read only migration-relevant content (do not automatically read private runtime dirs, unrelated task drafts, or credentials; treat the last 30 commits as clues only). Report:

1. **V3 Contract Reachability Diagnosis**:
   - Compute static UTF-8 byte estimates of effective project rule chains on `root_start`, `subdir_start`, and `root_cross_module_edit` (hard cap **12,288 B**; separate static estimates from client measurements).
   - Flag empty `AGENTS.override.md` shadowing, `AGENTS.md` + `GEMINI.md` coexistence (double-load risk; report duplicate bytes only after evaluating actual selection/expansion), and cyclic or broken includes.
2. **V4 Dual-Authority Status Diagnosis**:
   - Identify every writer that can **independently mutate completion status for the same task** (list read-only mirrors carrying authority + version separately). Recommend one single authoritative source.
3. **Fact Drift & Contradictions**:
   - Cross-check commands, paths, and architecture claims against code and CI.
   - Distinguish **outdated doc** vs **implementation deviating from contract**. When evidence is insufficient to decide, mark `待裁定` and preserve the original contract—never overwrite safety contracts to match code.
4. **Consumer-Protected Deletion & Relocation Table**:
   - Every proposed deletion or move must answer: *"If removed, which client or workflow loses its sole entry point, constraint, or rationale?"*
   - No consumer (filler, directory trees, generic coding advice) → propose deletion.
   - Scenario-specific SOP → migrate to `.agents/skills/<name>/SKILL.md`.
   - Stable boundary / rationale → migrate to `docs/ARCHITECTURE.md` or `docs/adr/` (propose `Superseded` on an old ADR only when its replacement is confirmed accepted by the project's process).
   - Rules better enforced by linters/CI → flag as transition rules until tooling is actually enforced.
5. **Client Shims & Migration Map**:
   - Map every legacy file (keep / slim / merge / archive / delete) and estimate new root `AGENTS.md` bytes.
   - For active `CLAUDE.md` / `.cursor/rules/` consumers, preserve client-unique semantics and convert shared rules to verifiable single-direction pointers.
   - Check whether any workflow hardcodes `$land-the-plane` before aliasing it to `handoff` (do not duplicate a second `SKILL.md`).

## Stage 2: Execute Approved Migration

1. Before deleting or altering active rules or legacy client entry points, verify replacement consumers can locate the new entry and **preserve existing uncommitted work** (note: creating a new Git branch does not automatically protect dirty working-tree changes; never mix unrelated uncommitted files).
2. Ensure every retained real-world pitfall is traceable in the migration map; update root `AGENTS.md` using `../assets/agents-template.md`.
3. Report before/after route byte estimates, actual static checks executed (listing manually verifiable items if no checker exists and marking unverified items honestly), and a counterfactual three-route canary verification plan.
