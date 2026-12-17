---
name: weekly-planning
description: "Plan an ISO week after retro: check entry gates, map calendar load, align all 8 Work Areas, lock 3-5 outcomes in W{NN}-outcomes.md, scaffold living weekly HTML plan, and validate with plan_check.py. Triggers: 'план на неделю', 'планирование', 'weekly plan', 'WNN plan', 'outcomes'."
---

# Weekly Planning

Plan upcoming ISO week `W{NN}` after closed `W{NN-1}` retro. Keeps a single living weekly HTML page (`scripts/living_week.py`) + validated 8-Area contract (`scripts/plan_check.py`).
**Output language:** match user's language (natural Russian or English, never caveman prose).

## Setup (in project `AGENTS.md` / `CLAUDE.md`)
Configure: `owner` (optional GitHub), `reports_dir` (default `reports`), task-to-repo routing, optional opt-in Project board (default none), and the **8 Work Areas**:
1. `delivery` — Delivery (`Обучение и проведение`)
2. `sales` — Sales (`Продажи, деньги и партнёрства`)
3. `systems` — Systems (`Системы, агенты и операции`)
4. `content` — Content (`Контент и публичное знание`)
5. `people` — People (`Люди и обязательства`)
6. `strategy` — Strategy (`Продукт и стратегия`)
7. `research` — Research (`Ресёрч`)
8. `wealth` — Wealth (`Wealth` — daily `sport` + `reflection` habits, 14/week)

## Iron Rules
- **#0 `Planning ≠ Execution`:** do not execute week tasks or edit production code during planning — approve plan, write outcomes/issues, publish week first.
- **#1 All 8 Work Areas mandatory:** every weekly outcomes file and living plan covers all 8 Areas (never omit `Research` or `Wealth`).
- **#2 Entry gates:** warn/block if prior retro `W{NN-1}` left open `W{NN-1}` issues or pipeline snapshot is stale (`>7d`).
- **#3 People & proposal discipline:** verify latest direct comms/CRM before promising client outcomes; add commercial proposals to outcomes ONLY on explicit buyer signal.
- **#4 Live-load cap:** `≥5` live events in calendar = overload week → block backlog debt and new experiments beyond paid delivery + top revenue lever.
- **#5 Realistic time math:** every agent-delegated outcome costs `≥1h` founder time (brief + review), never `0h`. Verify every deadline date against actual calendar dates before committing.
- **#6 Public/privacy boundary:** never hardcode private local paths, internal Project IDs, secrets, or private DMs in shared templates or public repos.

## Workflow (5 Steps)

### 1. Resolve Week Context & Gather Inputs (Parallel)
```bash
python3 skills/weekly-planning/scripts/living_week.py context --workspace . --reports-dir reports --json
```
Read in parallel: prior retro `W{NN-1}.md` + `W{NN-1}-outcomes.md`, monthly plan / OKR file if present, calendar events for `W{NN}` + `W{NN+1}` (D-7 prep + count live events for ≥5 overload rule), and open GitHub `W{NN-1}`/`W{NN}` issues (via `skills/manager/scripts/manager_fast.py search` if Level 2).

### 2. Draft 3 Plan Options & Interview Founder
Present compact week slice (calendar load, D-7 prep, carry-over, top money lever) + **3 clear options** (e.g. Focused / Balanced / Stretch) with explicit trade-offs and 1 recommendation.
Lock:
- **3–5 measurable outcomes** (`O1..O5`) with verifiable check criteria, real deadline dates, and owner issues.
- **All 8 Area goals** (including `Research` and `Wealth`).
- **Hard-block decisions** (what is explicitly deferred).
- **Founder hour cap** against real free calendar slots.

### 3. Scaffold & Fill `W{NN}-outcomes.md`
```bash
python3 skills/weekly-planning/scripts/plan_check.py --scaffold --week W{NN} --year YYYY --file reports/W{NN}-outcomes.md --lang en
```
Use `--lang ru` for Russian workspaces. Fill `## Outcomes` (real criteria + real issue refs, never `#N`), `## Area Goals` / `## Цели Областей` (exact 8 rows), `## Hard-block decisions`, and `## Status` (`pending` per outcome ID until retro).

### 4. Sync Issues & Living Weekly HTML
- Level 2 (GitHub): list specific new/updated issues and get explicit user approval before creating issues; apply `W{NN}` via mechanical rule (outcomes + dated external commitments + active blockers only); sync opt-in Project board only if configured.
- Living HTML plan (create once per week; `daily` updates markers inside it):
```bash
python3 skills/weekly-planning/scripts/living_week.py create --workspace . --reports-dir reports
```
Populate the 7 day columns inside `<!-- daily:kanban -->` (each card carries `data-area="<id>"` from the 8 canonical IDs), **remove all `data-placeholder="true"` cards**, preserve any past days as read-only historical facts, and update summary counters. Preserve `<!-- daily:updated -->`, `<!-- daily:kanban -->`, `<!-- daily:day-slice -->`, and `data-habit` checkboxes.

### 5. Validate (`PASS` Required) & Wrap Up
```bash
python3 skills/weekly-planning/scripts/plan_check.py --check --week W{NN} --year YYYY --file reports/W{NN}-outcomes.md
```
Fix any validation failure (wrong week/year header, missing Area, duplicate ID, empty criteria or `#N`, missing Hard-block/Status, placeholder, secret/private leak) before finishing. Show changed files; ask before committing (`docs: weekly plan WNN`).
