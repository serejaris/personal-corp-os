---
name: use-haiku
description: "Delegate read-only scouting, log reading, server status checks, test runs, and long-file summaries to a Claude Haiku 5.5 subagent in Claude Code, with a tight brief it actually follows. Use before any Agent call with model haiku and on 'use haiku', 'используй хайку', 'хайку как руки', 'хайку-разведчик'."
---

# Use Haiku (Claude Code Only)

Haiku 5.5 = fast, cheap scouting hands for the orchestrator. Decisions, code edits, plans, and PR reviews stay with the orchestrator. (Claude Code only; other harnesses configure subagent models differently.)
**Output language:** match user's language (natural Russian or English, never caveman prose).

## Delegate vs Keep
- **Delegate:** server status via ready read-only commands (`ssh`, logs, `pgrep`, `mode=ro` DB); repo lookup (`file:line` definitions/callers); summarizing long files/search dumps; running tests and reporting failures only; visual screenshot/frame checklist checks.
- **Keep:** code/canon edits; plans/architecture/trade-offs; PR review / "done" verdict; dead-code deletion claims (require orchestrator check); human-facing writing (posts, emails, scripts — issue/ticket text is OK).
- **Cost & capability anchor** (verified 2026-11-22; sources: [Prompting Haiku 5.5](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-haiku-5-5), [Haiku 5.5 overview](https://platform.claude.com/docs/en/models/haiku-5-5/overview), [Claude Code subagents](https://docs.anthropic.com/en/docs/claude-code/subagents)): `$0.10/$0.50` per 1M tokens ≤100K (`$0.50/$2.50` >100K; 1M window, 128K output — ~20× cheaper than Sonnet 5.5, ~40× cheaper than Opus 5.5; Terminal-Bench 4.0: 39.2% vs Sonnet 70.6%).

## Invocation Rules
- Always pass `model: "haiku"` explicitly on the `Agent` call (overrides agent file, `CLAUDE_CODE_SUBAGENT_MODEL`, and session model).
- Built-in `Explore` inherits session model unless `model: "haiku"` is passed. Prefer `Explore` for search/summaries (lacks Edit/Write); for `ssh`/Bash scouting, list allowed commands explicitly in brief.
- Cloud providers (Bedrock/Vertex): alias `haiku` may resolve to Haiku 4.5 — pass full ID `claude-haiku-5-5`.
- Effort: `low` for short commands/summaries; `medium` for >3-step repo searches (on `low`, Haiku skips searches and stops early).
- Verify actual model via `/tasks`; `"⚠ This agent switched to …"` means fallback ran.

## 7-Part Brief Order
Haiku starts with empty context (`Explore` does not load `CLAUDE.md`). Pre-check: can you state in 1 sentence what to find, return, and when to stop? If not, do not use Haiku.
1. **Role & boundary (1 line):** read-only scout — change, start, or stop nothing.
2. **Hard bans:** never print secret values; open SQLite only with `mode=ro`; no `pkill`/`killall`/`rm -rf`.
3. **Numbered exact commands:** Haiku executes literally (`head -c 1500` hides the tail). Bound output so target facts survive, or specify exact fields to extract.
4. **Fallback on common failure:** e.g. missing path → `find ~ -name <X>` and retry.
5. **Date & timezone:** if time/web-sensitive, run `TZ=<zone> date` via command — never ask Haiku to convert timezones.
6. **Report format:** numbered items matching steps, facts with `file:line` or command output, command errors verbatim, `"unchecked"` section at end; cap summary bullet count. Brief format overrides agent-file format.
7. **Stop rule:** stop after item N; no unsolicited improvements. For multi-step chains add: `"Keep working until everything asked for is done, and only stop to ask when you can't go on"`.
- **Never request reasoning traces** (`"explain how you thought"`, `<thinking>`) — triggers `reasoning_extraction` refusal; ask for output + evidence.
- **If ever used for a code edit:** require running real verification (tests/build/command) before reporting, or naming what wasn't run and why.

## Accepting the Report
Treat output as raw evidence: verify the critical fact with 1 command before acting (launch, close, delete); recalculate time/money/sums yourself; double-check `"not found"` for output truncation.

## Example Brief
```text
Read-only scout. Change, start, or stop nothing.
Never print secrets; open DBs only with file:...?mode=ro; no pkill/killall/rm.

1. ssh prod 'tail -n 8 ~/app/logs/worker.log'
2. ssh prod 'pgrep -af worker.py || echo no-worker'
3. ssh prod 'ls ~/app/out/' — list all filenames.
4. TZ=Europe/Moscow date '+%Y-%m-%d %H:%M'
Missing path: ssh prod 'find ~ -name <name>' and retry.

Reply: items 1–4, facts from output only, command errors verbatim, end with "unchecked". Stop after item 4.
```
