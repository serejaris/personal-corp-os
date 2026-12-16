---
name: daily
description: "Daily standup & task reconciliation: gather recent git commits, batched GitHub W{NN} issues/PRs, local day plan, and calendar; update today's plan + living weekly HTML slice. Triggers: 'дейли', 'стандап', 'план на день', 'daily standup', 'daily check-in'."
---

# Daily Standup

Reconcile live reality against day plan in 4 fast turns: **snapshot → targeted check → update day + living week → summary**.
**Output language:** match user's language (natural Russian or English, never caveman prose in user-facing output or plan files).

## Modes (Auto-Detect)
- **Level 1 (files only, no GitHub):** read `daily/` or `tasks/` + local git commits; write `daily/YYYY-MM-DD.md`.
- **Level 2 (GitHub configured in `AGENTS.md`/`CLAUDE.md`):** run `scripts/daily_snapshot.py` (1 batched GraphQL query + parallel git scan) instead of N+1 `gh issue view` loops.

## Step 1 — Parallel Snapshot (1 cmd)
```bash
python3 skills/daily/scripts/daily_snapshot.py --workspace . --owner "${PERSONAL_CORP_OWNER:-}"
```
Flags: `--date YYYY-MM-DD`, `--repo <path>` (repeatable), `--json`.
- Scans local git repos (last 48h), fetches open `W{NN}` issues (with `## Now` / `## Сейчас` parsed) + open PRs in 1 paginated GraphQL call, locates today/yesterday day files, `W{NN}-outcomes.md`, and `reports/W{NN}-plan.html`.
- Never run serial `gh issue view` per card; never invent calendar/inbox state if external tools unavailable (list unchecked channels explicitly under `Unchecked` / `Не проверено`).

## Step 2 — Targeted Check
Only inspect items snapshot flagged:
- Open `W{NN}` issues with empty or stale `## Now` / `## Сейчас` (`Where:`/`Waiting:` or `Где:`/`Ждёт:`).
- Unfinished items carried from yesterday's plan — verify live before carrying forward or dropping; never silently drop an unverified commitment.
- Connected channels (calendar, email, chat) if configured in workspace.

## Step 3 — Priority & Update
Sort into 3 tiers:
- **P0 (must do today):** paid delivery, promises to people/clients due today, critical outages, revenue blockers, unanswered client/money threads `>24h`.
- **P1 (movable without breaking promise):** early prep, approved PRs ready to merge, follow-ups `>48h` silence.
- **Agent / Deferred:** automated tasks, dated waits (what to check, when, where to log).

Update:
1. Day file (`tasks/W{NN}/YYYY-MM-DD.md` or `daily/YYYY-MM-DD.md`): delta-only edits, founder actions only (drop past meetings, notifications, closed items, explicit `DECLINE` → surface as close/drop choice).
2. If `reports/W{NN}-plan.html` exists (from `weekly-planning`), update ONLY inside markers `<!-- daily:updated -->`, `<!-- daily:kanban -->`, `<!-- daily:day-slice -->` — keep past days read-only, highlight today, keep future days intact.

## Rules & Stop Signals
- **Privacy:** never copy verbatim private DMs, secrets, tokens, card numbers, or private meeting URLs (Zoom/Meet) into workspace plan files.
- **Honesty:** never fabricate numbers or copy yesterday's statuses without live check.
- **Outbound:** never send messages or push code repos without explicit approval.
- **Boundaries:** daily updates day slices only — never rewrite `W{NN}-outcomes.md` (owned by `weekly-planning` / `weekly-retro`).
