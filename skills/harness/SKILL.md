---
name: harness
description: "Set agent working mode for the session via a 4-line header: role (executor, orchestrator, critic), subagent model, effort, and max parallel subagents. Triggers: '/harness', header with fields 'режим:', 'модель:', 'эффорт:', 'макс:' (or English mode/model/effort/max)."
---

# /harness — Agent Working Mode

User configures session behavior via a 4-line header (omit any field for default; user supplies their own available model):
```text
/harness
режим: оркестратор, критик
модель: <model>
эффорт: низкий
макс: 3 субагента
```
**Output language:** match user's language (natural Russian or English, never caveman prose).

## Fields
- **режим / mode** (comma-separated):
  - `исполнитель` / `executor` (default): executes work directly.
  - `оркестратор` / `orchestrator`: plans, splits tasks, delegates to subagents, integrates results; does NOT edit files directly.
  - `критик` / `critic`: independently inspects files, screenshots, and checks before handoff; names what is unfinished.
  - Combined (`оркестратор, критик`): delegates execution and verifies output before reporting.
- **модель / model:** subagent model (default: current session model). Pass explicitly on every subagent call. If unavailable or subagents unsupported in current harness → state in 1 line and execute directly.
- **эффорт / effort:** `низкий`/`low` (terse, minimal extra checks, no side research), `средний`/`medium` (default: standard verification), `высокий`/`high` (deep research, alternatives, full per-step verification). Set harness reasoning effort if supported; otherwise match behavior.
- **макс / max:** concurrent subagents (default `3`; max `2` touching overlapping areas on one project — give each a disjoint file zone).

## Execution Rules
1. Confirm active mode on line 1 of reply: `режим: ... · модель: ... · эффорт: ... · макс: ...`.
2. Persist mode until session end or a new `/harness` header.
3. Orchestrator: give each subagent 1 task, disjoint file zone, and done criterion; wait for completion notifications instead of polling loops.
4. Critic: never repeat subagent claims as fact — verify files/outputs directly and report discrepancies.
5. Never estimate agent wall-clock time; state step order and verification check instead.
