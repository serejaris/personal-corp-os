---
name: retro
description: "Lightweight Level-1 weekly retrospective for file-based Personal Corp workspaces (no GitHub required): review week's daily notes and commits, interview founder across work Areas, save WNN retro and next-week focus. Triggers: 'ретро', 'итоги недели', 'retro', 'weekly review'. For GitHub issues, 8-Area scorecard, and Phase 5.5 triage use weekly-retro."
---

# Retro (Level 1 — Local Files)

Fast weekly retrospective for file-based workspaces without GitHub.
Need GitHub issue triage, 8-Area outcomes scorecard, or automated Phase 6 gate? Use `weekly-retro` instead.
**Output language:** match user's language (natural Russian or English, never caveman prose).

## Two Modes (Never Mix)
Finish looking back (facts + lessons + next-week candidates) BEFORE planning next week. If user asks to plan early → list uncovered items, let user choose.

## Workflow (4 Steps)
1. **Gather week facts (parallel, silent):**
   - Read week's `daily/YYYY-MM-DD.md` (or `tasks/W{NN}/*.md`), `reports/W{NN}-outcomes.md` if present, and `git log --oneline --since=...` across workspace repos.
   - Summarize observed wins, stalled items, and open promises in ≤10 lines.
2. **Short structured interview (1 question at a time, ≤2 lines each):**
   - Ask only what files do NOT show: why stalled items moved/slipped, offline wins/calls, friction/what annoyed founder, energy/recovery (`Wealth`).
   - Check all 8 Work Areas briefly: `Delivery`, `Sales`, `Systems`, `Content`, `People`, `Strategy`, `Research`, `Wealth`.
   - Save every new fact immediately into `retros/W{NN}.md` (or `reports/W{NN}-retro.md`).
3. **Compile `W{NN}` summary:**
   - Start with plain-language week story (zero issue codes/jargon).
   - Sections: `Done`, `Stalled / Carried`, `Area notes (8 Areas)`, `Lessons → concrete system changes`, `Candidates for next week`.
4. **Wrap up:** show diff, ask before committing if git repo. Hand off candidates to `weekly-planning`.

## Stop Signals
- Inventing numbers not present in files or user facts.
- Giving recommendations before interview finishes.
- Mixing retro and next-week scheduling silently.
- Overwriting past daily logs (keep history intact).
