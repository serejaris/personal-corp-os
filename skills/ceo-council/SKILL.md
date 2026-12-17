---
name: ceo-council
description: "Strategic project analysis by parallel isolated subagents playing real published experts (Paul Graham, Hormozi, Levels, Naval, Jobs, Goldratt). Hired experts persist in HQ council/ and return on future runs. Triggers: business decisions, growth/product strategy, competitive analysis, 'ceo council', 'совет директоров', 'сео каунсил'."
---

# CEO Council — Independent Strategic Analysis

Run parallel isolated subagents as real, well-known figures with published philosophies (no fictional titles like "Head of Growth", no cross-agent coordination). Synthesize consensus + disagreements, then let user hire favorites into `council/`.
**Output language:** match user's language (natural Russian or English, never caveman prose).

## Execution Rule
- Launch ALL experts in **one message** via parallel subagent tool calls (`Task` / `Agent` with `subagent_type: "general-purpose"`, `model: "opus"` or `inherit`). Never use bash/shell scripts to launch experts.

## Roster Storage (`council/`)
Location: `council/` in HQ root (folder with `me.md`/`AGENTS.md`/`CLAUDE.md`), or current project root if not in HQ (record custom folder path in project rules). Commit changes if in git.
Layout: `council/README.md` (roster: name, lens, hired date, sessions), `council/<slug>.md`, `council/<slug>.svg`, `council/sessions/YYYY-MM-DD.md`.
Persona schema (`council/<slug>.md`): frontmatter (`name`, `slug`, `hired`, `sessions`, `portrait: <slug>.svg`) + sections `## Lens` (1 sentence), `## Mental models` (3–6), `## Sources`, `## Instruction`, `## Past advice` (dated 1-liners).

## Steps 0–7
0. **Load roster:** read `council/README.md` and all `council/*.md` if present. Hired experts appear first in Step 2 with lens + last advice. Missing folder → skip to Step 1 (created in Step 7).
1. **Scan & propose:** read `AGENTS.md`/`CLAUDE.md` (or `README.md`), `me.md`, `.claude/rules/`, top-level files/plans. Propose **4–6 real people** tailored to project stage (examples: PMF — Paul Graham, Pieter Levels, Rob Fitzpatrick; Offer/sales — Alex Hormozi, Chris Voss; Solo leverage — Naval Ravikant, Sahil Lavingia; Taste — Steve Jobs, Dieter Rams; Ops — Eliyahu Goldratt, Andy Grove; Cohorts — Wes Kao, Seth Godin; Engineering — Uncle Bob, Kent Beck). If user asks for "new ones", exclude current roster.
2. **Assemble council (mandatory user choice):** ask user with multi-select (hired first marked `"в штабе"` / `"on roster"`, then 4–6 new proposals + lens; allow custom names). **Min 2 experts** (3–4 optimal); never pick experts yourself.
3. **Gather ONE identical data block:** key metrics/money, strategy/plans/calendar load, product ladder, `git log --oneline -10`, past `council/sessions/`. Skip vanity metrics (stars/traffic). Paste identical data into every prompt.
4. **Build prompts:** for each expert inject `NAME`, `Lens + Mental models + Instruction`, `Past advice` (if hired), user's exact question, identical `Data` block, instruction: *"Answer as [NAME]: concrete, opinionated, top 3 actions first, match data language."*
5. **Execute:** spawn all selected experts in one parallel turn; wait for all results.
6. **Synthesize (mandatory):** save `council/sessions/YYYY-MM-DD.md` containing: `Question`, `Council Members`, per-expert key findings, `Consensus`, `Disagreements` table (`Expert | Position | Argument`), `Plan` (if requested: steps by week, owner, metric), `Decisions` (`_To be filled after discussion._`). If user asked for HTML, render alongside and open.
7. **Hire:** ask once (`multiSelect`): **"Who stays on the council?" / "Кого оставить в совете?"**
   - New hires: create `council/<slug>.md`, add row to `council/README.md`, draw abstract lens portrait `council/<slug>.svg` (simple shapes via `https://github.com/serejaris/visual-grammar` or plain geometric SVG with name, never a face).
   - Returning hires: increment `sessions`, append 1 line to `Past advice`. Support `"enrich persona with book X"` under `Sources`. Commit `council/`.
