---
name: weekly-planning
description: >-
  Turn retro findings and open backlog into weekly outcomes, routed GitHub issues,
  and an optional visual week board. Use after weekly-retro or on "план на неделю",
  "weekly planning", capacity, or priorities.
---

# Weekly Planning

## Scope: Planning Is Not Execution

Allowed during planning:
- Read context sources (calendars, issues, GitHub Projects, backlog files, retro notes)
- Write approved planning artifacts (`retros/W{NN}-outcomes.md`, approved issues, GitHub Project entries, optional `reports/W{NN}-plan.html`)

Blocked during planning:
- Start outcome implementation
- Create deliverables (code, content, briefs, proposals, production changes)
- Spawn execution agents for coming-week work

If the founder asks to execute an item mid-planning, pause or finish planning first and handle execution as a separate task.

## Process

### 1. Collect tasks

Scan in parallel:
- Previous retro log and proposed Area Goals in `$RETRO_LOG_PATH/W{NN-1}.md`
- Open `W{NN}` issues (from prior retro) and all open repo issues: `gh search issues --owner $YOUR_OWNER --state open`
- Active GitHub Projects
- Calendar events (meetings, lectures, mentoring)
- New founder inputs from discussion

### 2. Map calendar and capacity

Establish from calendar and local date:
- Today's date and ISO week range (`W{NN}`, Monday to Sunday)
- Fixed events and known deadlines
- Founder hours budget: allocate 60% of available working hours to planned work and keep 40% buffer
- Hard-block decisions (work the founder explicitly caps, defers, or declines)

Ask only for facts missing from sources, one question at a time. Verify current date before writing deadlines. Never set a past deadline. For same-day deadlines, add a time boundary such as "by EOD".

### 3. Group by Work Area

Group tasks by `areas` and `routing` from `Agent Operations Config`:

| Area | Scope |
|---|---|
| Delivery | Product and service shipping commitments |
| Sales | Revenue, pipeline, deals, partnerships |
| Systems | Internal tools, agents, automation, operations |
| Content | Blog, videos, social media, public knowledge |
| People | Commitments to team, clients, community |
| Strategy | Product direction, planning, cross-cutting decisions |
| Wealth | Recovery habits (sport, reflection) |

### 4. Eisenhower split and delegation

Ask per task: does this need founder judgment, or can an agent execute it from the issue description? Agents handle important execution tasks that do not need founder judgment.

| Priority | Needs founder judgment | Agent-executable from issue |
|---|---|---|
| Important + Urgent | Founder today | Agent starts now |
| Important + Not urgent | Founder schedules this week | Agent runs async |
| Not important + Urgent | Batch or decline | Agent runs async |
| Not important + Not urgent | Parking lot or drop | Drop |

### 5. Choose outcomes

An outcome is a verifiable Friday result, not a task ("By Friday, X is true").

- No cap at 3, pick what fits capacity
- Give every outcome a measurable check
- Include both founder-owned and agent-delegated outcomes
- Treat active B2B and sales deals as outcomes, not bonuses
- Present options derived from the backlog and let the founder select or edit before locking

Example:
```text
Outcome: New feature launched
Check: deployed to production, 0 critical bugs by Friday
Founder: final UX decisions, announcement copy
Agent: implementation, tests, deploy script
```

### 6. Write canonical week file

Write `$RETRO_LOG_PATH/W{NN}-outcomes.md` (default `retros/W{NN}-outcomes.md`). This file is the canonical week record read by `weekly-retro`.

```markdown
# W{NN} Outcomes (YYYY-MM-DD to YYYY-MM-DD)

## Founder Hours Budget
- Available: Xh
- Planned (60%): Yh
- Fixed events: ...

## Outcomes
| ID | Outcome | Check | Issues | Owner | Status |
|---|---|---|---|---|---|
| O1 | ... | ... | owner/repo#N | founder / agent | open |

## Status
Populated by weekly-retro at week close.

## Area Goals
| Area | Goal |
|---|---|
| Delivery | ... |

## Hard-block Decisions
- ...
```

### 7. Create issues and add to GitHub Project

Route every issue to the repo owning its domain per `routing` in `AGENTS.md` / `CLAUDE.md`.

Before creating any issue:
1. Verify current state and check duplicates: `gh issue list -R $YOUR_OWNER/$REPO --search "<keywords>" --state all`
2. Propose the issue list to the founder
3. Create approved issues labeled `W{NN}`

Add every `W{NN}` issue to the configured GitHub Project (`project_id`, `owner`) under view `W{NN}` and verify:

```bash
gh project item-add $PROJECT_ID --owner $YOUR_OWNER --url $ISSUE_URL
gh search issues --owner $YOUR_OWNER --label "W{NN}" --state open
```

Fill created issue links into the `Issues` column of `$RETRO_LOG_PATH/W{NN}-outcomes.md`.

### 8. Optional visual weekly board

`reports/W{NN}-plan.html` is an optional visual board, not the canonical week file. Generate it only when an HTML week view is wanted. Resolve the ISO week from local date via the script (never hardcode `W34` or copy a prior filename or `localStorage` key):

```bash
python3 skills/weekly-planning/scripts/living_week.py context --workspace . --json
python3 skills/weekly-planning/scripts/living_week.py create --workspace .
```

Before presenting `reports/W{NN}-plan.html`:
1. Remove every `data-placeholder="true"` element.
2. Fill all seven day columns with accepted work, assigning one `data-area` per card.
3. Keep exactly one pair of `daily:updated`, `daily:kanban`, and hidden `daily:day-slice` markers. Only a department-template `daily` skill or an optional script refresh mutates these marked regions. HQ `skills/daily` writes only `tasks/YYYY-MM-DD.md` and never touches HTML.
4. Mark past days closed with actual facts, highlight today, keep future days as plan.
5. Configure the three display time zones and seven Work Areas in the page script so card color comes from Area metadata.
6. Put each accepted Area goal into its Area definition (Area Explorer derives cards from the board and stores no second task list).
7. Keep Wealth (or its configured name) as the recovery Area and leave its week-scoped browser `localStorage` habit state untouched.

## Setup

Reads config from `AGENTS.md` / `CLAUDE.md`. Run `corp-doctor` first to generate or repair this block, or add manually:

```markdown
## Agent Operations Config

### Repos (scanned during retro and planning)
repos:
  - owner/repo-1
  - owner/repo-2

### GitHub Project
project_id: N
owner: your-github-handle

### Paths
retro_log_path: retros/
reports_dir: reports

### Task Routing
routing:
  - pattern: "backend, bugs"
    repo: owner/backend-repo
  - pattern: "content, marketing"
    repo: owner/content-repo
  - pattern: "strategy, cross-cutting"
    repo: owner/main-repo

### Optional Visual Board
local_timezone: system
display_timezones:
  - Europe/Berlin
  - Europe/Moscow
  - America/Argentina/Buenos_Aires
areas:
  - delivery
  - sales
  - systems
  - content
  - people
  - strategy
  - wealth
wealth_habits:
  - sport
  - reflection
```
