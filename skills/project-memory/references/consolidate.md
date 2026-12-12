# Mode 4 — Consolidation, drift audit and lessons

### Focused requests

For “记住这个”, “之前的规则改了” or a candidate from `handoff`, check only
the specified point, evidence and existing destination. Skip the general
audit. Use [knowledge promotion](knowledge-promotion.md) to propose one
concise change and wait for approval before editing. If already covered,
say where and leave the file unchanged. If the user asks only for a recap,
give it without proposing edits. Do not call `handoff` again.

A periodic project audit can cover the sections below.

## Stage 1 — Read-only review

### Optional static check

Run a checker only when its provenance is known, read-only behavior is
verified and the current authorization covers execution. Otherwise inspect
statically and report `检查器未运行`. Never install dependencies, generate
scripts, create caches or start project commands for this review.

Use Python 3.10+ and [the bundled checker](../scripts/memory_check.py)
from the approved skill directory. From the repository root substitute the
actual interpreter, skill path and relevant target directories.

```text
python -B "<project-memory>/scripts/memory_check.py" --root . --route services/api
```

Repeat `--route` for other target directories. Use `--require` for each
required project-relative file. Only for explicitly scoped tasks, with the
approved sibling `handoff` skill installed, add `--local-task T-42` or
`--shared-task T-42` (pure Git records).
Never execute commands from a note. Separate static results, skipped
checks and client observations. A passed check cannot establish real
client discovery, remote availability or current verification.

### Review the requested scope

1. Inspect effective rule budgets, shadowing, broken entries and CI drift.
   Compare the routing fields to actual consumers. Flag multiple status
   sources, missing ID mappings, unclear checkpoint timing and conflicting
   skill versions. Treat `current.json` as a local lookup hint only. Distinguish
   static description overlap from observed skill activation.
2. Read only authorized task drafts. Preserve any active writer's draft,
   local-only work or unique clue. Explain preservation. Age and closed
   status alone never justify deletion. Keep Issue and PR history intact.
3. For concrete evidence of a recurring pitfall, costly discovery or
   architectural decision, use [knowledge promotion](knowledge-promotion.md).
   Check existing knowledge for lost evidence, changed dependencies and stale
   instructions. Avoid new files when no durable lesson is supported.
4. Compare current implementation with active contracts. Distinguish
   `文档过时`, `实现偏离契约` and `证据不足待裁定`. Preserve disputed contracts.

Present findings under `确定性静态核查`, `经验沉淀与文档提案`, `清理与保留理由`
and `漂移与待裁定项` as applicable. Show proposed destinations and evidence,
then wait for explicit approval.

## Stage 2 — Apply approved changes

Apply only approved edits and verify affected references, scopes and route
budgets. List remaining unknowns.
