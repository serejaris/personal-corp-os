---
name: weekly-retro
description: >-
  Close an ISO week by scoring planned outcomes against evidence, interviewing the
  founder and Work Areas, triaging open W{NN} issues to zero, and batching W{NN+1}
  backlog and canonical updates. Use on "ретро", "weekly retro", or week close.
---

# Weekly Retro

## Setup

Reads `Agent Operations Config` (from [weekly-planning](../weekly-planning/SKILL.md#setup)) and `Weekly Retro Config` (from [references/config.md](references/config.md)) in `AGENTS.md` / `CLAUDE.md`. Run `corp-doctor` first to generate or repair config, or add the blocks manually using [references/config.md](references/config.md).

Default retro directory: `$RETRO_LOG_PATH` = `retros/`. One week label rule applies everywhere: `W{NN}` for the closing week, `W{NN+1}` for next week.

## Rules

1. **Retro before planning**: retro looks back, planning looks forward. If the founder asks to switch to planning early, list uncovered topics and ask whether to skip or finish first.
2. **Ask, never assume**: unclear calendar entry or missing context gets a direct question, one question at a time.
3. **Sourced numbers**: verify every number against the trust hierarchy below. If founder states a number different from a canonical source, show both values and write only after resolution.
4. **Phase write boundary**: Phase 2 writes all notes, candidate issues, and proposed canonical edits immediately to `$RETRO_LOG_PATH/W{NN}.md` (comments on existing issues allowed). New issues run in batch in Phase 5.2 and canonical file edits run in batch in Phase 6 after owner approval.
5. **Interview before advice**: gather facts and finish Phase 2 before offering recommendations.

### Numbers trust hierarchy

| Source | Priority | Use |
|---|---|---|
| Live query (DB, API, dashboard) | 1 | Canonical when available |
| Canonical file (dated snapshot) | 2 | Baseline, check freshness |
| Memory or notes | 3 | Context only, not decisions |
| Founder verbal statement | Verify | Cross-check against 1 and 2 before writing |

## Phase 1: Gather Data

Create `$RETRO_LOG_PATH/W{NN}.md` first. All notes from Phases 1 to 4 land in this single file.

Run in parallel across configured repos:

```bash
# 1. Commits in the closing week
for repo in $YOUR_REPOS
do
  echo "=== $repo ==="
  git -C "$repo" log --oneline --after="YYYY-MM-DD" --before="YYYY-MM-DD" | head -10
done

# 2. Issues closed or updated in the closing week
gh search issues --owner $YOUR_OWNER --updated "YYYY-MM-DD..YYYY-MM-DD" --json repository,number,title,state

# 3. Open issues in main repo
gh issue list -R $YOUR_OWNER/$YOUR_MAIN_REPO --state open --json number,title --limit 30

# 4. Open closing-week and carry-over W* issues
gh search issues --owner $YOUR_OWNER --state open --json repository,number,title,labels,createdAt \
  --jq '[.[] | select(.labels | any(.name | test("^W[0-9]+$"))) | {repo: .repository.nameWithOwner, n: .number, title, labels: [.labels[].name | select(test("^W[0-9]+$"))], created: .createdAt}]'
```

Inspect spillover comments on open `W{NN}` issues to count prior spillovers. Show the founder a data summary and carry-over aging table (`Issue | Repo | Title | Prior spillovers | Labels`), flagging items with 2+ spillovers for Phase 5.1. Ask for a calendar screenshot if helpful, continuing without it if none is given.

## Phase 1.5: Outcomes Scorecard (required before Phase 2)

1. Read `$RETRO_LOG_PATH/W{NN}-outcomes.md` (written by `weekly-planning` at week start).
2. If the file is missing, stop and ask the founder: reconstruct retroactively from last week's retro summary and tasks (mark header `Reconstructed: YYYY-MM-DD`, baseline only), or skip the scorecard and run open topics. Never silently skip.
3. For each outcome row (`O1..ON`), gather evidence in parallel via fast subagents: linked `gh issue view`, calendar events, artifacts or `git log`, and configured comms.
4. Fill `Status` in `$RETRO_LOG_PATH/W{NN}-outcomes.md` (every `done` requires evidence):

| Status | Criteria |
|---|---|
| done | All check criteria met and backed by evidence |
| partial | Some criteria met, gaps logged in Notes |
| miss | Not done, backed by evidence, root cause explored in Phase 2 |
| spillover | Moved to `W{NN+1}` with explicit causal blocker |
| dropped | Removed as obsolete during the week with reason |

5. Output the scorecard table (`ID | Outcome | Status | Evidence | Notes`) and hit rate (`done / total`) to the founder.

## Phase 2: Interview

Log every learned fact, candidate issue, and proposed canonical edit immediately in `$RETRO_LOG_PATH/W{NN}.md` (comments on existing issues allowed, new issues and canonical edits wait for Phases 5.2 and 6).

When an answer spans multiple topics: save all facts to `W{NN}.md`, echo back what was saved for confirmation, continue with the highest-priority uncovered topic, then return to skipped items.

### Interview order

1. **Outcomes gaps first** (when scorecard exists): cover every `miss`, `partial`, and `spillover` row to capture root causes. Skip `done` rows already proven by evidence.
2. **Optional configured topics**: walk remaining topics from `Weekly Retro Config` (skipping items already covered above) and clarify any ambiguous calendar entries. Default topics: Product delivery, Sales and pipeline, Calendar events, New initiatives, Research and strategy, Open question.
3. **Work Area goals**: visit every configured Area. Show observed task and activity facts first, then ask one question at a time:
   - What materially changed in this Area during the week?
   - What system improvement is backed by repeated evidence?
   - What should be the Area goal for next week?

Save answers under `## Area Interviews` and end with `## Area Goals` (`Area | Observed fact | Proposed next-week goal`) in `W{NN}.md`. A proposed Area goal becomes a commitment only when `weekly-planning` accepts it as an outcome.

## Phase 3: Advisory Analysis (optional)

Offer when retro surfaces 3+ unresolved risks or when the founder asks. Run 3 subagents in parallel:
- **Strategist**: patterns, risks, missed opportunities
- **Operations**: processes, automation, broken triggers
- **Growth**: funnel, conversion, missed revenue with numbers

## Phase 4: Compile Summary

Write the final summary into the same `$RETRO_LOG_PATH/W{NN}.md` (do not create a separate file):

```markdown
## Retro W{NN} (YYYY-MM-DD to YYYY-MM-DD)

### Outcomes scorecard
[Status table and hit rate from $RETRO_LOG_PATH/W{NN}-outcomes.md]
[If 4+ scored retros exist, add: Hit-rate trend: W{NN-3} X% / W{NN-2} Y% / W{NN-1} Z% / W{NN} W%]

### Done
- ...

### In progress
- ...

### Not touched
- ...

### Carry-over
- [items carried into W{NN}]

### Lessons and system updates
| Lesson | Planned update |

### Area goals for planning
| Area | Observed fact | Proposed next-week goal |
```

## Phase 5: Triage Closing Week, Then Create Next-Week Backlog

Run 5.1 to completion (0 open `W{NN}` issues verified) before starting 5.2.

### 5.1 Triage open `W{NN}` issues to zero

1. Collect every open `W{NN}` issue across repos (plus any older stale `W*` labels):

```bash
gh search issues --owner $YOUR_OWNER --label "W{NN}" --state open \
  --json repository,number,title,labels,createdAt,assignees
```

2. Gather current status evidence per issue in parallel (5 to 10 issues per batch).
3. Present a triage table (`# | Repo | Title | Prior spillovers | Evidence | Propose | Reason`).
4. Apply terminal decision rules:
   - Every open `W{NN}` issue gets one of 4 decisions: **close**, **drop**, **promote** (to epic), or **spillover** (to `W{NN+1}` with explicit causal blocker). Leaving an item hanging is not allowed.
   - Items with 2+ prior spillovers require **close**, **drop**, or **promote**. Do not propose normal spillover.
   - Single override: allow `spillover` with reason `founder requested defer` only when the owner explicitly asks to defer after being warned, and add the item to `$RETRO_LOG_PATH/W{NN+1}-outcomes.md` so it returns in next week's scorecard.
5. After owner approval (batch approval is fine), execute each row:

| Decision | Action |
|---|---|
| close | `gh issue close <N> -R <repo> -c "<evidence>"` and verify closed state |
| drop | `gh issue close <N> -R <repo> -c "dropped: <reason>"` and queue the drop reason for Phase 6 decisions/insights update |
| promote | Remove `W{NN}`, add `epic:<slug>`, create or link parent epic issue, add to project as long-running |
| spillover | Remove `W{NN}`, add `W{NN+1}`, comment `spillover W{NN} -> W{NN+1}: <reason>`, append row to `$RETRO_LOG_PATH/W{NN+1}-outcomes.md` (create file if absent) |

6. Verify zero open closing-week issues before entering 5.2:

```bash
gh search issues --owner $YOUR_OWNER --label "W{NN}" --state open
```

If any remain open, stop and finish 5.1 first.

### 5.2 Create approved `W{NN+1}` backlog

For each candidate action item recorded in Phase 2:
1. Check for duplicates: `gh issue list -R $YOUR_OWNER/$REPO --search "<keywords>" --state all`.
2. Confirm with the founder that it is an actionable task, its scope, and target repo per `routing` in config.
3. Create approved issues labeled `W{NN+1}` and add them to the GitHub Project:

```bash
gh label create "W{NN+1}" -R $YOUR_OWNER/$REPO --color "D4C5F9" 2>/dev/null || true
gh issue create -R $YOUR_OWNER/$REPO -t "..." -b "..." -a $YOUR_OWNER --label "W{NN+1}"
gh project item-add $YOUR_PROJECT_ID --owner $YOUR_OWNER --url <issue-url>
```

Output the `Backlog W{NN+1}` table (`# | Repo | Task`) and filter command:
`gh search issues --owner $YOUR_OWNER --label "W{NN+1}" --state open`

## Phase 6: Canonical Updates and Wrap-up

1. Keep `$RETRO_LOG_PATH/W{NN}.md` and `$RETRO_LOG_PATH/W{NN}-outcomes.md` in `$RETRO_LOG_PATH` (do not move to an archive folder).
2. Present proposed canonical edits gathered in Phases 2 and 5.1, then apply approved edits in batch:
   - Insights and strategy file (lessons, caveats, dropped-track reasons)
   - Data and numbers file (fresh snapshots)
   - Roadmap and focus file (dropped tracks, criticals)
   - `AGENTS.md` / `CLAUDE.md` (new operating rules)
3. Show the diff of all changed canonical files.
4. Ask "Commit changes?" (never commit automatically). If approved, make one atomic commit per repo: `docs: weekly retro W{NN}`.
5. Never push without explicit request.
