# Retaining and revisiting project knowledge

Use during consolidation or migration for a concrete lesson. Stay within
the parent mode's read-only stage until the user approves changes.

## Select evidence

Keep a lesson when it changes a future action and has a durable source,
such as a merged fix, reproducible observation, accepted decision or
explicit project requirement. A single costly discovery may qualify.
Leave one-off debugging, pending guesses, temporary blockers and personal
preferences in their original scope. Omit sensitive values, credentials,
private conversation excerpts and machine-specific personal paths.

For “以后都这样”, capture the intended scope. For “这坑别再踩了”, retain
the verified remedy and mark any unproven cause as uncertain. For a
correction, compare the old and proposed guidance. Show the precise update
and flag unresolved conflicts instead of appending contradictory advice.
When the user means “only this session”, keep the instruction in context.

## Choose one destination

Check existing project docs first. Prefer a targeted edit to duplication.

| What a future reader needs | Destination |
|---|---|
| Unenforced project or module constraint | Nearest applicable `AGENTS.md` |
| Repeatable, error-prone procedure | Relevant skill, when a real workflow uses it |
| Stable subsystem boundary or data flow | Existing architecture document |
| Rationale for a major decision | Draft `Proposed` ADR under the team's process |
| Environment dependency or recurring pitfall | Relevant guide, or a focused `docs/knowledge/<topic>.md` if needed |
| Progress, blockers or the next task step | Existing task channel, outside long-term knowledge |

For a guide, add a short “when X, read Y” pointer in the closest applicable
rule or skill **only if needed**. Keep full notes out of startup context.
Avoid placeholder directories and secondary status lists.

## Propose a scoped entry

State the trigger, observed behavior, action, evidence and condition for
reassessment. Keep inferences distinct from verified causes. Use durable
references the intended reader can access. Adapt the following example.

```markdown
### 模型加载前缺少参数
- **适用范围**　<模块及版本>
- **现象与处理**　<可观察信号和已核实的最小操作>
- **依据**　<可访问的提交、文档或验证凭据>
- **复核条件**　<初始化流程或依赖版本发生变化>
```

On later reviews check the trigger and source against current evidence.
Propose updating or retiring stale advice only after checking its consumers.
If evidence conflicts or is missing, flag the uncertainty for review.
Never silently invalidate a contract or change an ADR's acceptance status.
