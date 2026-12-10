---
name: ceo-council
description: Use when needing strategic project analysis from multiple independent expert perspectives. Triggers on business decisions, growth strategy, product direction, competitive analysis, "совет директоров", or any situation where diverse opinions reduce blind spots. Hired experts are stored in the HQ and come back on the next run.
---

# CEO Council

Launch parallel isolated sub-agents as real public figures (Paul Graham, Alex Hormozi, Pieter Levels, Naval Ravikant, Steve Jobs, Eliyahu Goldratt). Each analyzes the same data block strictly through their published philosophy and mental models without seeing other experts, then synthesize consensus and disagreements.

Experts the user keeps are hired into HQ persona files and shown first on future runs.

## Launch Mechanics

Use the `Task` tool with `subagent_type: "general-purpose"` and `model: "opus"` (or `inherit`). Launch every selected expert in a single message with parallel `Task` calls. Never use bash, shell scripts, or background commands to launch experts.

```text
Task(
  subagent_type: "general-purpose",
  model: "opus",
  prompt: "<expert prompt with persona + data block>",
  description: "Paul Graham analysis"
)
```

## Roster Storage

Default folder: `council/` in the HQ root (folder with `me.md`, `AGENTS.md`, or `CLAUDE.md`). Outside an HQ, use `council/` in the project root. If the user specifies another path, use it and record that path in one line in `AGENTS.md` or `CLAUDE.md`. Commit `council/` changes if the folder is in git.

```text
council/
  README.md            # roster: name, lens, hired date, sessions count
  paul-graham.md       # persona file
  paul-graham.svg      # portrait
  sessions/
    2026-11-10.md      # council session
```

Persona file format:

```markdown
---
name: Paul Graham
slug: paul-graham
hired: 2026-11-10
sessions: 1
portrait: paul-graham.svg
---

## Lens
One sentence describing how this expert views plans.

## Mental models
- 3-6 named models or principles

## Sources
- Books, essays, or talks (titles, links, optional user book notes)

## Instruction
Behavior in council, for example "be ruthless about non-core work", "demand unit economics", "ask what users said".

## Past advice
- 2026-11-10: one-line summary of advice and outcome
```

## Step 0: Load Roster

Read `council/README.md` and all persona files if `council/` exists. Hired experts appear first as candidates in Step 2 with their lens and last advice. If `council/` does not exist yet, create it in Step 7.

## Step 1: Scan Context and Propose Candidates

Read `CLAUDE.md` or `AGENTS.md` (fallback `README.md`), `me.md` if present, `.claude/rules/`, top-level layout, and active plans or tasks.

Propose 4-6 real-world candidates tailored to the project's stage and goals in addition to hired experts. Each must have a published philosophy and track record. If the user asks for new experts only, propose only people outside the roster.

| Focus | Example real personas |
|---|---|
| Early product, PMF | Paul Graham, Pieter Levels, Rob Fitzpatrick |
| Offer, pricing, sales | Alex Hormozi, Chris Voss, Donald Trump (negotiation) |
| Leverage, solo business | Naval Ravikant, Sahil Lavingia, Justin Welsh |
| Product taste | Steve Jobs, Dieter Rams, Julie Zhuo |
| Operations, bottlenecks | Eliyahu Goldratt, Andy Grove, Keith Rabois |
| Education, cohorts | Wes Kao, Maven founders, Seth Godin |
| Engineering discipline | Robert C. Martin (Uncle Bob), Kent Beck, John Carmack |

## Step 2: Assemble Council

Ask the user with `AskUserQuestion` (`multiSelect: true`) before launching any expert. Never pick experts unilaterally.

- List hired experts first (marked `"в штабе"`), then the 4-6 new candidates with lens and fit.
- Allow `"Other"` for custom names (for example `"давай Илона Маска и Будду"`).
- Minimum: 2 experts (if the user picks 1, suggest a second for disagreement).
- Recommended maximum: 3-4 experts total for signal-to-noise, even when the candidate list combines hired directors and 4-6 new proposals.

## Step 3: Gather Identical Data Block

Build one shared data block for every expert:

- Key metrics, revenue, and data files found during scan (skip vanity metrics such as stars, clones, and raw traffic)
- Strategy, plans, calendar load, product ladder
- Recent decisions (`git log --oneline -10`)
- Prior sessions in `council/sessions/`

## Step 4: Build Expert Prompts

For each selected expert, combine their persona file (or new proposal) with the identical data block:

```text
You are [NAME]. Think strictly through your published philosophy:
[Lens + Mental models + Instruction]

Your past advice to this user: [Past advice, if any]

The question: [user's question or goal]

Data:
[DATA BLOCK, identical for all experts]

Answer as [NAME] would: concrete, opinionated, with the 3 actions you would take first.
Respond in the same language as the data block.
```

## Step 5: Execute

Launch all selected experts in parallel per Launch Mechanics and wait for every response.

## Step 6: Synthesize

Write the synthesis to `council/sessions/[DATE].md`:

```markdown
# Council Session: [DATE]

## Question
## Council Members
## [Expert 1]: Key Findings
## [Expert 2]: Key Findings
## Consensus
## Disagreements
| Expert | Position | Argument |
## Plan
[If a plan was requested: steps by week, owner, measurement]
## Decisions
_To be filled after discussion._
```

If the user asked for HTML, render an HTML page beside the markdown file and open it in the browser.

## Step 7: Hire and Update Roster

Ask once with `AskUserQuestion` (`multiSelect: true`): `"Кого оставить в совете?"`

- For each chosen new expert: create `council/<slug>.md`, add a row to `council/README.md`, and draw `council/<slug>.svg` showing their lens with simple shapes via `visual-grammar` (https://github.com/serejaris/visual-grammar), or a plain SVG with name and one geometric shape if the skill is unavailable (no faces).
- For each participating hired expert: increment `sessions` and append one line to `Past advice`.
- If the user asks to enrich a persona with a book or source, read it and add notes under `Sources`.
- Commit `council/` if in git.
