---
name: weekly-retro
description: "Full Level-2 weekly retrospective with GitHub: parallel snapshot (git + batched GraphQL), outcomes scorecard + all 8 Work Areas, short interview, triage open W{NN} issues to zero, and Phase 6 auto-gate. Triggers: 'ретро', 'weekly retro', 'week review', 'итоги недели', 'WNN retro'."
---

# Weekly Retro (Level 2 — GitHub + 8-Area Scorecard)

Structured weekly retrospective around 2 deterministic scripts: `scripts/retro_snapshot.py` (parallel gather) + `scripts/retro_gate.py` (Phase 6 validation).
For file-only workspaces without GitHub, use `retro`.
**Output language:** match user's language (natural Russian or English, never caveman prose in replies or retro docs).

## Setup (in project `AGENTS.md` / `CLAUDE.md`)
Configure: `owner` (or `PERSONAL_CORP_OWNER`), repo list, `retro_log_path` (default `reports/`, aligned with `weekly-planning` outcomes), canonical data files, task-to-repo routing, optional Project board (opt-in only; default none), and the **8 Work Areas**:
1. `Delivery` (`Обучение и проведение`)
2. `Sales` (`Продажи, деньги и партнёрства`)
3. `Systems` (`Системы, агенты и операции`)
4. `Content` (`Контент и публичное знание`)
5. `People` (`Люди и обязательства`)
6. `Strategy` (`Продукт и стратегия`)
7. `Research` (`Ресёрч`)
8. `Wealth` (`Wealth` — sport, sleep, reflection)

## Two Modes (Never Mix)
Retro = look back + close week to zero open `W{NN}` items. Planning = look forward. Never switch to planning silently — list uncovered retro topics and ask user first.

## Iron Rules
1. **Ask, don't assume:** calendar title ≠ what happened; clarify unclear events.
2. **Verify before create:** search duplicates (`gh issue list --search` / `manager_fast.py search`) before opening any issue; not every mention is a task.
3. **Save immediately:** write learned facts into `$RETRO_LOG_PATH/W{NN}.md` on the spot ("noted" without writing = lost).
4. **No fabrication & numbers hierarchy:** live DB/API (1) > dated canonical file (2) > notes (3); verbal founder numbers → cross-check against #1–2 and surface any divergence before writing.
5. **Plain-language summary first:** top section of `W{NN}.md` tells week's story in plain human words without issue IDs or internal tags.
6. **Phase 2 writes ONLY to `W{NN}.md`:** zero issue creation, CRM edits, or canonical mutations during interview. Batch issues in Phase 5, canonical updates in Phase 6.
7. **All 8 Work Areas + Outcomes Scorecard required:** read `$RETRO_LOG_PATH/W{NN}-outcomes.md` before Phase 2; verify every `done` row with live evidence. Money/revenue outcomes are binary (`done` or `miss` — never `partial`).
8. **Zero open `W{NN}` / `retro:W{NN}` items before Phase 6:** every item gets 1 of 4 terminal decisions (`close`, `drop`, `promote`, `spillover` with explicit causal reason). Leaving items hanging is forbidden.
9. **No stale rollover & `DECLINE` check:** 3rd consecutive spillover (`weeks_open >= 2`) is forbidden — force `close`/`drop`/`promote`. Before spilling over any person-dependent task, check latest direct comms; explicit `DECLINE` forbids spillover → `drop` (`not_planned`) with proof.
10. **Outbound safety:** never send messages to 3rd parties without explicit user approval on exact text.

## Phase 1: Parallel Gather (Pre-Interview)
Create/open `$RETRO_LOG_PATH/W{NN}.md` first, then run 1 parallel snapshot:
```bash
python3 skills/weekly-retro/scripts/retro_snapshot.py --week W{NN} --year YYYY --owner "${PERSONAL_CORP_OWNER:-}" --workspace . --retro-dir reports
```
- Computes exact ISO week bounds (handles `W01` → prior year `W52`/`W53`), scans repos in parallel, runs paginated GraphQL for open `W{NN}` + updated week issues + `retro:W*` carry-over with exact calendar age (`stale_rollover: true` at `2+` weeks), and locates `W{NN}-outcomes.md` (checks `--retro-dir`, `reports/`, `retros/`).
- Show compact summary (wins, carry-over table by age, collector errors/truncation). Optional: ask for calendar export/screenshot if calendar CLI unavailable.

## Phase 1.5: Outcomes Scorecard & 8 Areas (Pre-Interview)
1. Read `W{NN}-outcomes.md`. Missing → STOP, ask user: (a) reconstruct retroactively with `**Reconstructed:** YYYY-MM-DD (no original plan)`, or (b) skip scorecard explicitly (requires `--allow-missing-outcomes` at Phase 6 gate).
2. Verify live evidence per row (`gh`/git/canonical files) and fill `## Status`: exact token (`done` · `partial` [never for money] · `miss` · `spillover` · `dropped`) + non-empty Evidence.
3. Assess all **8 Work Areas** (`moved` / `flat` / `dropped` / `promoted`).
4. Bring ONLY `miss`/`partial`/`spillover` + 8 Areas into Phase 2 (skip proven `done` rows).

## Phase 2: Interview (Writes ONLY to `W{NN}.md`)
- One topic / 1–2 line question at a time; check verifiable facts beforehand.
- Order: (1) unresolved `O#` rows; (2) uncovered delivery/sales/calendar/initiatives; (3) all 8 Work Areas (what changed, repeated-evidence system fix, proposed next-week goal → `## Area Goals`); (4) friction & lessons.
- Multi-topic answer → batch-write to `W{NN}.md`, echo saved bullets for confirmation, resume top uncovered topic.
- Recommendations ONLY after interview completes.

## Phase 3–5: Advisory (Opt), Summary, Backlog
- **Phase 3 (optional):** 3 parallel advisory lenses (Strategist, Operations, Growth) if 3+ unresolved risks or user asks.
- **Phase 4:** write final `## Retro W{NN}` summary inside `W{NN}.md` (plain summary → scorecard + hit-rate trend if 4+ weeks → Done/In progress/Not touched/Carry-over → Lessons → system updates → 8-Area goals).
- **Phase 5 (after user approval):** create action-item issues in routed owner repos (`gh issue create` / `manager`), adding to Project board ONLY if opt-in board configured.

## Phase 5.5: Triage `W{NN}` to Zero
Resolve every open `W{NN}` / `retro:W{NN}` issue from snapshot via approval table:
- **close:** `gh issue close <N> -R <repo> -c "Proof: <evidence>"`
- **drop:** `gh issue close <N> -R <repo> --reason not_planned -c "dropped: <reason>"` + record decision in canonical log
- **promote:** strip `W{NN}`/`retro:W{NN}`, link parent epic via Sub-issues API
- **spillover:** re-label to `W{NN+1}` / `retro:W{NN+1}` + causal blocker comment + row in `W{NN+1}-outcomes.md` (forbidden if `stale_rollover` or person sent `DECLINE`)

Verify open count = **0** before Phase 6.

## Phase 6: Canonical Updates, Gate, Wrap-Up
1. Batch-update canonical files (insights, data, roadmap, `AGENTS.md`/`CLAUDE.md`) and keep `W{NN}.md` + `W{NN}-outcomes.md` in `$RETRO_LOG_PATH`.
2. Run deterministic closure gate (`PASS` required before closing):
```bash
python3 skills/weekly-retro/scripts/retro_gate.py --week W{NN} --outcomes "$RETRO_LOG_PATH/W{NN}-outcomes.md" --retro "$RETRO_LOG_PATH/W{NN}.md" --owner "${PERSONAL_CORP_OWNER:-}"
```
Pass `--offline` ONLY in non-GitHub workspaces (online mode fails if `--owner` / `PERSONAL_CORP_OWNER` is empty). If founder explicitly chose to skip scorecard in Phase 1.5, omit `--outcomes` and pass `--allow-missing-outcomes`. Gate enforces: zero placeholders/HTML comments, all 8 Work Areas unique + filled, `Outcomes` ↔ `Status` IDs 1:1 with exact status & non-empty evidence, non-empty retro summary, open `W{NN}` = 0.
3. Show diff of changed files; ask `"Commit changes?"` (`docs: weekly retro WNN`); never push without explicit request.
