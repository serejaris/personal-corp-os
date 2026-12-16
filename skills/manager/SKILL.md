---
name: manager
description: >-
  Issue-first task manager for Personal Corp: Level 1 local task files (no GitHub) or Level 2
  GitHub issues (owner repo routing, mechanical W-label, parent epic, ## Now / ## Сейчас live
  state, Proof close, fast batched GraphQL via manager_fast.py). Syncs sessions into issues and
  answers track status ("что по <track>"). Triggers: any file edit/artifact task, "создай issue",
  "синкни сессию", "manager", "track status". Not daily/weekly plans (daily, weekly-planning).
---

# Manager — Session ↔ Tasks / GitHub Issues Bridge

**Output language:** match user's language (natural Russian or English, never caveman prose in replies or issues). Technical tokens (`repo#N`, `W{NN}`, CLI commands, paths) stay verbatim.

## Pick Level (Auto-Detect)
Check workspace `AGENTS.md` / `CLAUDE.md`:
- **Level 1 (no GitHub configured):** keep tasks as plain Markdown files under `tasks/` (`tasks/YYYY-MM-DD-<slug>.md` or `tasks/backlog.md`). No `gh`, no boards, no sub-issues. Follow Level-1 flow below.
- **Level 2 (GitHub configured):** full Issue-first + batched GraphQL (`scripts/manager_fast.py`) + Iron Invariants below.

## Level 1 — Local Files Only
- **Read («что по X» / status):** scan `tasks/` + `daily/`, return compact status table (`File | Status | Next step`); zero writes.
- **Write (sync session):** update matching `tasks/` file (`Status`, `Next`, dated `Updates` bullet) or create `tasks/YYYY-MM-DD-<slug>.md` with scope checklist + verifiable done criterion. Keep plan concise; ask before destructive changes.

## Level 2 — Iron Invariants (1–3 always, 6–9 write/close, 11 pre-edit)
Global Project boards are **opt-in** (default `"project": null`; only sync a board if explicitly configured in `AGENTS.md`).

1. **Mechanical `W{NN}` rule:** apply `W{NN}` ONLY to: weekly outcomes (`W{NN}-outcomes.md`); dated external commitments this week; active inbound leads needing reply; blockers needing founder decision this week. Technical agent subtasks and container epics → **NO `W{NN}`**.
2. **Exact 1 parent epic** via GitHub Sub-issues API (never duplicate as markdown `Parent: #N`). No matching epic → ask user with recommendation before creating.
3. **Track = title + epic membership:** never invent track-labels.
4. **Opt-in Project placement:** update Project board ONLY when configured for that repo/client.
5. **Parent visibility:** on an opt-in board, keep visible parent track on board too.
6. **Work log + `## Now` / `## Сейчас`:** on `OPEN` issue, update live state (`Where:`/`Waiting:` or `Где:`/`Ждёт:` + `Updated:`/`Обновлено:`) and add max 1 concise work comment per session × issue (with commit `refs`/SHA). Pure mechanical re-label → no comment. Visual result → attach screenshot (branch `shots`, never commit images to `main`).
7. **Granularity (no chat-log mega-issues):** parent holds goal, children, decisions; independent deliverables → child issues.
7a. **Atomicity (pre-create):** 1 issue = 1 verifiable outcome ("done when X"). Multi-outcome checklists (≥2 independent top-level `- [ ]` under acceptance criteria) → epic + sub-issues.
8. **Close checklist (Proof mandatory):** split unresolved forks/open questions to separate issues; log dated follow-ups in day plan; close or annotate sibling issues; partial delivery → close with Proof, split tails to new issues.
8a. **Close duplicates immediately:** keep issue with real work; close duplicate `--reason not_planned` pointing to surviving `#N`, migrate unique details, strip `W{NN}`.
9. **Live state (`OPEN/CLOSED`, `## Now`/`## Сейчас`, `W{NN}`):** read live state first (`scripts/manager_fast.py`). If next step is unclear, stale (`stale_now: true`), or conflicts with reality → verify primary source (`stale_now: false` only reflects timestamp order). Unchanged agreement → preserve `Waiting:`/`Ждёт:` verbatim; zero new facts → skip write. New decisions → update body + live state. On Level 2, never leave scratch birth-files in `tasks/`; pass issue body via `/tmp/<slug>.md`.
10. **Clean body:** deliverable + verification + source link only (target ≤15 lines excl. prompt; no vague one-liners).
11. **Issue before first edit:** any task editing files, committing, or shipping starts with found/created issue in routed owner repo.

## Fast Path: `scripts/manager_fast.py`
Use 1 batched GraphQL call instead of 5–15 serial `gh search`/`gh issue view` calls (automatically parses `## Now`/`## Сейчас`, computes `stale_now`, flags epic 90/100 sub-issue cap, redacts secrets):
```bash
M=skills/manager/scripts/manager_fast.py
python3 "$M" search "term 1" "term 2" [--repo name] [--state open|all] [--owner your-github-handle]
python3 "$M" read your-github-handle/repo#12 your-github-handle/repo#15
python3 "$M" track your-github-handle/repo#10 --workspace .
python3 "$M" track "project-name" --workspace .
```
- Owner auto-resolves from `--owner`, `PERSONAL_CORP_OWNER`, or `gh api user`.
- Add `--json` for machine-readable output.
- If `gh_issue.sh` is installed in the workspace, route all writes (`create`, `ensure`, `comment`, `now`, `close`, `shot`, `block`, `board`) through it; otherwise use `gh issue` / `gh api` following [references/write-mode.md](references/write-mode.md).

## Modes & Output
- **Read («что по …», «статус», track query):** silent preflight → `manager_fast.py track` / `search` → compact table (`repo#N «title» | state | parent | labels | stale_now | waiting`), list false positives under `IGNORED`, show gaps/drift; zero writes.
- **Write («синкни сессию», sync):** silent preflight (read tasks index + check `git status`) → `manager_fast.py search` → 5–15 line plan → apply per auth mode (`ask-each-time` default, or `execute-after-plan` in config; always ask if missing epic, unclear repo, public-repo privacy risk, bulk/destructive edit, or conflicting facts) → clean closed issues from today's plan.
- **Format:** always show `<repo>#N «human title»` (never bare `#N`). Commit trailers: `Refs owner/repo#N` (or `Closes owner/repo#N` with Proof posted before push).
- **Title formula:** `{action verb} {specific object}` (1 action, no domain prefixes like `ops:`/`blog:`, no emojis; check legacy titles on dedup via epic `subIssues`).
- **Public repo gate:** before writing to ANY public repo, strip private paths, internal CRM slugs, personal handles, payment facts, private URLs.

## Level-2 Reference Map (Read On Demand)
- [references/modes.md](references/modes.md) — mode selection, language, preflight
- [references/read-mode.md](references/read-mode.md) — read algorithm, live GraphQL, false positives
- [references/write-mode.md](references/write-mode.md) — write flow, commit links, opt-in board sync, day-plan cleanup
- [references/search.md](references/search.md) — multi-key search & GraphQL/jq guards
- [references/parent-epic.md](references/parent-epic.md) — parent epics, aggregate parents, `Related` block
- [references/w-labels.md](references/w-labels.md) — ISO week & `backlog` label rules
- [references/titles.md](references/titles.md) · [references/templates.md](references/templates.md) — title formula & body templates
- [references/output.md](references/output.md) · [references/mistakes.md](references/mistakes.md) · [references/crm.md](references/crm.md) — output templates, anti-patterns, CRM anchor
