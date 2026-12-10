# AI Context Template

Single canonical schema for storing session handoff context in a GitHub issue comment.

## Schema

```markdown
<!-- AI-CONTEXT:START -->
## Context | IN_PROGRESS
**Files:** `file.py:45`, `other.py:120`
**Done:** task1, task2
**Next:** next task
**Resume:** One-line summary for cold start
<!-- AI-CONTEXT:END -->
```

Header status values: `IN_PROGRESS`, `DONE`, `BLOCKED`.

## Example

```markdown
<!-- AI-CONTEXT:START -->
## Context | IN_PROGRESS
**Files:** `handlers/start.py:45-78`, `data/config.yaml`, `handlers/payment.py:120`
**Done:** analyzed current bot flow, verified 3-step checkout target
**Next:** simplify `handlers/start.py`, run staging smoke
**Resume:** Cutting intermediate checkout steps in `handlers/start.py` to restore conversion.
<!-- AI-CONTEXT:END -->
```

## Fields

| Field | Content |
|---|---|
| Header status | `IN_PROGRESS`, `DONE`, or `BLOCKED` |
| `Files` | Key `path:line` anchors for fast navigation |
| `Done` | Completed steps in this issue |
| `Next` | Immediate next concrete actions |
| `Resume` | One-line cold-start summary with the key decision or blocker |
