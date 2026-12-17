---
name: daily
description: "Daily standup & HQ focus across all departments: read department task routes from HQ AGENTS.md/CLAUDE.md, run fast batched daily_snapshot.py (git + GitHub W{NN} issues w/ stale_now + PRs) or local tasks/*.md, update tasks/YYYY-MM-DD.md + living weekly HTML slice. Triggers: 'что сегодня', 'дейли', 'стандап', 'план на день', 'daily standup'."
---

# Daily Standup

Read live tasks fresh from department sources every run; day file is a linked slice, never a second source of truth.
**Output language:** match user's language (natural Russian or English, never caveman prose in replies or day files).

## Step 1 — Read HQ Rules & Routes (Mandatory Gate)
1. Get local date from system time.
2. Read HQ `AGENTS.md` or `CLAUDE.md`:
   - Find department task routes (e.g. `Обучение: ../learn. Задачи отдела лежат в ../learn/tasks/.` or GitHub owner/repos/opt-in board).
   - Find `Правила приоритета` / priority rules (what ranks highest, daily cap, which labels/columns mean waiting on human).
3. **No task routes defined → STOP.** Report missing routes and offer to add 1 route line per department; never guess paths.

## Step 2 — Gather Sources (Parallel, No N+1)
- **Local department files (`tasks/*.md`):** read every file except `README.md` and `_template.md`; skip closed (`принято`/`завершена`/`снята`).
- **GitHub (Level 2):** run 1 parallel snapshot instead of serial `gh issue view` loops:
  ```bash
  python3 skills/daily/scripts/daily_snapshot.py --workspace . --owner "${PERSONAL_CORP_OWNER:-}"
  ```
  Flags: `--date YYYY-MM-DD`, `--repo <path>` (repeatable), `--json`.
  Scans local git repos (48h), fetches open `W{NN}` issues (with `## Now` / `## Сейчас` + `stale_now` parsed) and open PRs in 1 paginated GraphQL call, locates today/yesterday day files, `W{NN}-outcomes.md`, and `reports/W{NN}-plan.html` / `reports/W{N}-plan.html`.
- Unreadable source → log under `Не прочитано` / `Unchecked` with reason.
- For each open task extract: state (`## Now`/`## Сейчас` `Where:`/`Где:`, fallback `**Status:**` / file `Текущее состояние`), next step (`Waiting:`/`Ждёт:`, fallback `**Next:**` / `Следующий шаг`), waiting-on-human flag, due date / `W{NN}`. Missing field → `не указано` / `unspecified`.

## Step 3 — Prioritize & Write Day File
- **If HQ defines `Правила приоритета`:** follow them strictly for `Сегодня` cap and section order (`Ждёт решения человека`, `Просрочено или заблокировано`, `В работе`, `Остальное открытое`, `Не прочитано`). If absent, skip `Сегодня` and note in chat that user can create priority rules via `grill-me` (or use 3 operational tiers: **P0** paid/due-today/critical/`>24h` client inbound; **P1** movable/approved PRs/`>48h` silence; **Agent/Deferred**).
- Drop closed items, past meetings, notifications, explicit `DECLINE` (surface as close/drop fork). Live-verify carried items before dropping.
- **Day file path:** write `tasks/YYYY-MM-DD.md` (default per `templates/hq/AGENTS.md`; use `tasks/W{NN}/YYYY-MM-DD.md` or `daily/YYYY-MM-DD.md` if configured). If file exists, replace task slice only and preserve human notes untouched. Omit empty sections.
- **Living weekly HTML:** if `reports/W{N}-plan.html` / `reports/W{NN}-plan.html` exists, update ONLY inside `<!-- daily:updated -->`, `<!-- daily:kanban -->`, `<!-- daily:day-slice -->` — keep past days read-only, highlight today, leave future days intact.

## Chat Reply & Boundaries
- Chat reply ≤7 lines: waiting on human, today's focus, day file path, unread departments (+ reason), missing priority rules note if any. Ask questions only AFTER writing day file (except Step 1 missing-routes stop).
- **Read-only on department sources:** write only the day file (+ living week markers if present); never edit `W{NN}-outcomes.md`.
- **Privacy & honesty:** zero verbatim private DMs, secrets, tokens, card numbers, or private meeting URLs (Zoom/Meet) in workspace files; never copy yesterday's statuses without live check; never send messages or push code unasked.
