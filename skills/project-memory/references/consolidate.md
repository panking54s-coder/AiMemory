# Mode 4: Periodic Memory Consolidation & Drift Audit

Use this mode after major refactors, milestone completions, or periodically to prevent rule bloat and silent drift. **Output a proposal first and wait for confirmation before editing any file.**

## Audit Steps

1. **Gated Static Checks**:
   - Run an existing checker (e.g., `memory-check`) **only if** its provenance is known, its read-only behavior is verified, and current authorization covers execution.
   - Otherwise inspect statically verifiable fields directly and report `检查器未运行`.
   - Never install dependencies, generate new checkers, mutate caches, or run side-effectful verifications solely for consolidation.
2. **Resident Contract & Entry Health (`AGENTS.md` & subtree `AGENTS.md`)**:
   - Verify the deepest declared route remains ≤ **12,288 B** (root target 4–6 KiB) with no empty `AGENTS.override.md`.
   - Reconcile build/verification entry points against current configs and CI (flag broken entries or downgrade unverified ones).
   - Spot temporary patches or repeated multi-step SOPs that belong in `.agents/skills/`.
3. **Scoped Dynamic Draft Review & Knowledge Promotion**:
   - Inspect **only** task drafts within the user-approved scope.
   - **Preserve** any draft that still has an active writer, untransferred local work, or unique handoff clues—explain why (`closed` status or file age alone never justifies deletion; never alter remote Issue/PR history).
   - Distill durable architectural changes from recent merged work into proposed updates for `docs/ARCHITECTURE.md` or new `Proposed` ADRs (**never mark `Accepted` or change an existing ADR to `Superseded` unilaterally**).
4. **Drift & Skill Description Audit**:
   - Compare `docs/ARCHITECTURE.md` and `Accepted` ADRs against current code, explicitly separating `文档过时`, `实现偏离契约`, and `证据不足待裁定`.
   - **Statically evaluate** `.agents/skills/*/SKILL.md` descriptions for clarity and overlap (note explicitly that actual triggering requires runtime evidence on the target client).

## Proposal Format

Present findings under four headings before requesting approval:
1. `确定性静态核查`
2. `拟更新文档或草拟 Proposed ADR`
3. `拟压缩清理项（附保留校验）`
4. `漂移与待人工裁定项`
