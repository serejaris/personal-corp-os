---
name: retro
description: "Level-1 weekly retrospective for file-based HQ: walk all department tasks per AGENTS.md/CLAUDE.md, collect done/stalled/dropped/repeated patterns across 8 Work Areas, write tasks/retro-YYYY-WNN.md. Triggers: 'ретро', 'что было за неделю', 'итоги недели', 'retro'. For GitHub triage & scorecard gate use weekly-retro."
disable-model-invocation: true
---

# Retro (Level 1 — Department Tasks)

Runs from HQ. Looks back at closing ISO week across all departments.
Need GitHub issue triage (`open W{NN} = 0`), outcomes scorecard, or automated Phase 6 gate? Use `weekly-retro`.
**Output language:** match user's language (natural Russian or English, never caveman prose).

## Data Rule
Read department task files fresh every run. Never reconstruct week from chat memory or copy source tasks into a duplicate tracker. Retro file = linked slice; source of truth stays in department tasks.

## Workflow
1. Resolve closing ISO week + date bounds from system time (or user-specified week).
2. Read HQ `AGENTS.md` or `CLAUDE.md` and extract department task routes (e.g. `Обучение: ../learn. Задачи отдела лежат в ../learn/tasks/.`).
3. **No department routes → STOP.** Tell user HQ rules lack task paths and offer to add 1 line per department; never guess paths.
4. For each department read its rules + tasks:
   - Local files: `tasks/*.md` (exclude `README.md`, `_template.md`).
   - External tracker (e.g. GitHub via `gh`): read if configured.
   - Unreadable source → record under `Не прочитано` / `Unread` with reason.
5. **Zero tasks across all departments → STOP:** insufficient facts for retro.
6. Group week's facts:
   - `Сделано` / `Done`: accepted/closed within week with link/proof.
   - `Застряло` / `Stalled`: blocked, overdue, or idle all week.
   - `Снято` / `Dropped`: cancelled this week with reason.
   - `Повторяется` / `Repeated`: same blocker, work type, or human bottleneck in **2+ tasks** (never list 1-off).
   - Cover 8 Work Areas briefly when summarizing (`Delivery`, `Sales`, `Systems`, `Content`, `People`, `Strategy`, `Research`, `Wealth`).
7. Write `tasks/retro-YYYY-WNN.md` in HQ (create `tasks/` if missing). Start with plain-language summary, keep facts separate from conclusions, use relative links, omit empty sections.

## Chat Reply & Hard Bans
- Chat reply: 3–5 lines of fact-based takeaways, retro file path, and 1 question: which stalled items to drop, simplify, or continue.
- **Forbidden:** changing department task statuses/contents without human decision; hiding stalled items; inventing results without link/acceptance; switching into next-week planning inside retro.
