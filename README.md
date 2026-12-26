# Personal Corp OS

[![en](https://img.shields.io/badge/lang-en-blue.svg)](README.md)
[![ru](https://img.shields.io/badge/lang-ru-green.svg)](README.ru.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Validate](https://github.com/serejaris/personal-corp-os/actions/workflows/validate.yml/badge.svg)](https://github.com/serejaris/personal-corp-os/actions/workflows/validate.yml)

> Personal Corp is a way to run a one-person company through AI agents: tasks out of your head, departments instead of one person's memory, a weekly retro instead of "I'll sort it out someday".

This repo holds everything you need for that: the story of how the system works, templates for the HQ and a department, and the open skills for [Claude Code](https://docs.anthropic.com/en/docs/claude-code), Codex, and other harnesses.

**Start in one evening (Russian open guides):**
- [Install Personal Corp from scratch](https://book.vibecoding.phd/personal-corp-start/): step-by-step open book chapter (any harness, Windows workarounds, fresh-chat check, Level 2 GitHub Issues).
- [How an agent runs my tasks](https://sereja.tech/kak-agent-vedet-dela/): interactive walkthrough of passing a task across chats and harnesses.

By [Ris](https://t.me/ris_ai) — AI development & vibecoding. Русская версия: [README.ru.md](README.ru.md).

Walkthroughs on [sereja.tech](https://sereja.tech/) (Russian): [AI Agent Department](https://sereja.tech/otdel-agentov/) · [Personal Corp Codex](https://sereja.tech/blog/lichnaya-korporatsiya/) · [How an Agent Runs Tasks](https://sereja.tech/kak-agent-vedet-dela/).

## The problem: you are the bottleneck

Not because you work too little. Because strategy, memory, coordination, execution, and acceptance all sit in one pile — inside your head. While that is true, your department's throughput equals yours.

Hiring does not fix it: a new person takes the work but not the context, so you keep explaining. AI alone does not fix it either: an agent without context is the same new hire, except it does not remember yesterday.

The issue is not model strength. The issue is that context never leaves your head.

## What agent rules actually are

Agent rules are a plain text file sitting in a folder. No magic: text you read with your eyes and edit by hand.

Such a file lives in every folder, and its content differs.

![Every folder carries its own rules file: the HQ sees the whole system, a department sees only its domain](docs/images/rules-place-en.png)

Opening a folder, the agent learns three things from that file.

![What the agent learns: who works here, in which order to read, where the truth lives](docs/images/rules-inside-en.png)

Those three answers replace a long prompt. The agent gets them from the folder instead of your message, so you stop explaining the same thing every time.

## The core idea: the folder defines the view

Start the agent from the HQ and it reads the HQ rules and sees the map of the whole system. Start it from a department and it reads the department rules and sees that domain, its tasks, and its skills. Same model, different view, set by the folder rather than by a long prompt.

Everything else follows from that: for this to work, context has to leave your head into files, and those files have to sit in folders that carry rules.

## What a department is

A department is a folder that owns one domain and accumulates experience about it. Inside it has its own rules, its own tasks, and its own skills.

![A department: one domain next to the HQ with its own rules, tasks and skills](docs/images/department-en.png)

### Which departments people start with

I run about thirty. These are the usual first ones:

| Department | What it accumulates | Time to create it |
|---|---|---|
| Content | Voice, topics, finished texts, notes on what landed | You write regularly and re-explain your style every time |
| Research | Questions, found facts, sources, conclusions tied to decisions | You are looking up the same thing a second time |
| Sales | People, agreements, correspondence, deal status | You keep track of who was promised what in your head |
| Media | Briefs, prompts, finished assets, acceptance criteria | You generate images and video and the briefs get lost |
| Legal | Contracts, templates, wording you already agreed to | Every new contract is assembled from scratch |
| Finance | Expenses, subscriptions, recurring payments | You cannot recall what is charged every month |

A department exists for repetition. Work that happened once is fine living in the HQ.

## What a skill is

A skill is a written-down way of working that can be repeated. You walk the work by hand once, write the steps down, and from then on the agent runs them.

![A skill: your phrase, a line in the folder rules, the steps, the result](docs/images/skill-en.png)

## Four layers and who lives where

| Layer | Who acts | What lives here |
|---|---|---|
| Management | The human | Goal, priorities, limits, the right to say "good enough" |
| **Truth** | The human writes, the agent reads | Rules, memory, indexes, source of truth |
| **Operations** | The agent executes, the human accepts | Tasks, queue, statuses, runs, departments |
| Observation | The agent collects, the human looks | Dashboards, metrics, blockers |

A subagent lives only in the operations layer: it does not write truth about the system and does not accept results.

One test for any file: **is this truth about the system, or is it the result of work?** Truth sits in the folder from day one. Results are created by skills once there is something to record. That is why the templates ship no empty files for future reports, decisions, or glossaries.

## The route: how experience becomes capital

```mermaid
graph LR
    A["Task<br/>owner + criteria"] --> B["Execution<br/>human or agent"]
    B --> C["Acceptance<br/>good enough or not"]
    C --> D["Pattern<br/>what worked"]
    D --> E["Department memory<br/>rules and decisions"]
    E --> F["Priority<br/>next week"]
    F --> A
    style A fill:#8b5cf6,color:#fff
    style C fill:#f59e0b,color:#fff
    style E fill:#10b981,color:#fff
```

**1. Writing the task down.** A thought becomes a task once it has an owner, done criteria, and a place to live. Before that it lives in you. After that both a human and an agent can pick it up.

**2. Experience accumulating in departments.** Artifacts and decisions settle in a department — a separate folder for its own domain. Next time the agent reads the department instead of reading you.

**3. Retro with the agent.** Once a week you look at what worked and promote it into rules. Whatever you corrected twice becomes a written rule and stops needing you.

## The weekly rhythm

Three links on their own are a feature list. The rhythm turns them into a system.

```mermaid
graph LR
    R["retro<br/>what worked"] --> P["planning<br/>priorities of the week"]
    P --> D["daily<br/>living full-week view"]
    D --> T["tasks<br/>into departments"]
    T --> E["execution<br/>the trace goes back into the task"]
    E --> R
    style R fill:#f59e0b,color:#fff
    style P fill:#3b82f6,color:#fff
    style D fill:#64748b,color:#fff
    style T fill:#8b5cf6,color:#fff
    style E fill:#10b981,color:#fff
```

The rhythm answers the question that usually stays unanswered: when exactly does experience turn into a rule. Answer: at the retro, once a week, not "someday".

The same word gives a different result depending on the folder: "retro" inside a department means a slice of that department, "retro" in the HQ means a slice of the whole system. Folder rules win over general ones.

The `daily` skill builds today's plan in `hq/tasks/YYYY-MM-DD.md` (works with local files and GitHub Issues). At Level 2, `weekly-planning` refreshes the living seven-day board `WNN-plan.html`: the whole ISO week stays visible, past days keep their facts, today is highlighted, future days remain the plan, and browser-only habits persist locally.

## Three levels of task tracking

![Three levels of tasks: one list, day separate from long work, a shared tracker](docs/images/tasks-en.png)

## Templates

| Template | What it is |
|---|---|
| [`templates/hq`](./templates/hq/) | The HQ — the agent's entry point and the map of the system |
| [`templates/department`](./templates/department/) | A department — one domain with its own tasks and skills |

Departments sit **next to the HQ, not inside it**. Every template file opens with a line stating why it is there and which layer it belongs to.

## First step: 30 minutes today

1. Copy [`templates/hq`](./templates/hq/) to your machine and fill in `me.md`.
2. Open the agent from that folder and ask it to read `AGENTS.md`.
3. Create your first department from [`templates/department`](./templates/department/) next to the HQ and put one real task into it.
4. Install the plugin (see [Install](#install)) — it brings the weekly-rhythm skills.
5. Run the retro at the end of the week and planning at the start of the next one.

After two such weeks the department has its own memory, and part of the decisions stop going through you.

## Starter and weekly-rhythm skills

For day one on local files (`tasks/`, no GitHub required), four skills are enough: [daily](./skills/daily/), [manager](./skills/manager/), [retro](./skills/retro/), and [corp-doctor](./skills/corp-doctor/). Once tasks move to GitHub Issues (Level 2), add the full weekly loop:

| Skill | Level & link | What it does |
|-------|--------------|--------------|
| [corp-doctor](./skills/corp-doctor/) | Level 1 & 2 · Loop & Departments | Diagnoses and repairs HQ/departments, creates local or private GitHub `corp-*` departments (with ready `corp-research` and `corp-it` templates), routes issues |
| [manager](./skills/manager/) | Level 1 & 2 · Execution | Syncs session work into task files or GitHub issues and answers "what about this task" |
| [weekly-retro](./skills/weekly-retro/) | Level 2 · Pattern into memory | Facts, outcome scorecard, interviews, and next-week goals |
| [weekly-planning](./skills/weekly-planning/) | Level 2 · Priority | Outcomes, seven-day living plan `WNN-plan.html`, time allocation |

## Where this leads

| Stage | How you think | Where the bottleneck is |
|-------|---------------|-------------------------|
| Vibecoder | "Me and AI" | Context in your head |
| Operator | "I direct agents" | Coordination by hand |
| CEO | "I run a system" | No bottleneck, the system runs |

Your job shrinks to three moves: set the goal, pick the next move, accept the result.

Glossary — [CONTEXT.md](CONTEXT.md).

## Install

### Claude Code

Terminal:

```bash
claude plugin marketplace add serejaris/personal-corp-os
claude plugin install personal-corp-os@personal-corp-os
claude plugin details personal-corp-os
```

Claude Code Desktop or interactive `/plugin` flow:

1. Open **Plugins** or `/plugin`.
2. Add marketplace: `serejaris/personal-corp-os`.
3. Install `personal-corp-os`.

### Codex

This repo includes a Codex plugin manifest at [.codex-plugin/plugin.json](.codex-plugin/plugin.json).
Add the marketplace from GitHub, then install the plugin:

```bash
codex plugin marketplace add serejaris/personal-corp-os
codex plugin add personal-corp-os@personal-corp-os
```

After installation, start a new Codex thread and try:

```text
Use Personal Corp skills to plan my week.
```

### Single Skill

Use this when you want one skill folder instead of the whole plugin:

> Install this skill: `https://github.com/serejaris/personal-corp-os/tree/main/skills/daily`

Replace `daily` with any skill name from the table below.

## Core skills (15 active)

### System rhythm

| Skill | What it does |
|---|---|
| [corp-doctor](./skills/corp-doctor/) | One entry point to the loop: diagnose, repair, create local or GitHub departments (`corp-research` / `corp-it` templates included), route tasks, bootstrap HQ |
| [manager](./skills/manager/) | HQ tasks: writes session results to local task files or GitHub issues (fast batched GraphQL), answers "what about this task" |
| [weekly-retro](./skills/weekly-retro/) | Weekly retro: batched facts, 8-Area outcome scorecard, Area Interviews, release gate, and next-week goals |
| [weekly-planning](./skills/weekly-planning/) | Prioritized outcomes across 8 Work Areas plus a living full-week HTML plan refreshed by `daily` |
| [daily](./skills/daily/) | HQ daily focus: batched open tasks from all departments in `tasks/YYYY-MM-DD.md` |
| [retro](./skills/retro/) | HQ weekly retro (Level 1): done, stuck, and repeats across all local departments in `tasks/retro-YYYY-WNN.md` |

### From intent to tasks

| Skill | What it does |
|---|---|
| [idea](./skills/idea/) | Capture one voiced idea into a provenance-tracked folder with semantic index dedup |
| [grill-me](./skills/grill-me/) | One question at a time until the plan is actually clear |
| [harness](./skills/harness/) | One header sets the agent's mode: role, subagent model, effort, subagent limit |

### Agent orchestration and rules

| Skill | What it does |
|---|---|
| [ceo-council](./skills/ceo-council/) | Parallel subagents as real published experts for independent strategic analysis with persistent roster |
| [use-haiku](./skills/use-haiku/) | Hand scouting, log reading, status checks, and test runs to a Claude Haiku 5.5 subagent in Claude Code with a tight brief |
| [audit-agent-rules](./skills/audit-agent-rules/) | Audit `AGENTS.md` files and startup skill descriptions against Codex/Claude budgets; edit only after approval |

### Operations

| Skill | What it does |
|---|---|
| [benchmark](./skills/benchmark/) | Measure pipeline variants (ASR engine, notes LLM, judge) in an isolated container: time, dated cost per hour, quality |
| [bench-audit](./skills/bench-audit/) | Audit projects, tasks, and model harnesses/accounts (without reading secrets), find or bootstrap private `hq`, propose benchmark task types, log immutable `run_id` entries |
| [safe-public-release](./skills/safe-public-release/) | Allowlist-first provenance, license, security/privacy, and fresh-clone verification before publishing |
| [it-ram-doctor](./skills/it-ram-doctor/) | Find and kill process tails holding memory: idle Claude Code sessions, closed-app leftovers, orphans; pressure and RSS before/after |

### Experimental and optional packs

Nine specialized or trial skills (`avatar`, `daily-retro`, `fable-ruki-agenty`, `make-3d`, `make-landing`, `reverse-any-video`, `sdlc-milestones`, `seo-audit`, `tg-bot-ops`) live in [`experimental/README.md`](./experimental/README.md) outside the active plugin skill budget. Copy any folder into `~/.agents/skills/` or `~/.claude/skills/` when needed.

## Agents

A skill says how to do a job. An agent is who does it: a role with its own instructions and tool set. The plugin ships agents in [`agents/`](./agents/).

| Agent | Role |
|---|---|
| [seo-reviewer](./agents/seo-reviewer.md) | SEO auditor: checks index, links, markup and redirects on the live site, returns the top ten findings with proof and a fix |
| [blind-critic](./agents/blind-critic.md) | Blind critic: verifies anonymized reports on one task, gives a verdict per finding and ranks the reports |
| [uncle-bob](./agents/uncle-bob.md) | PR and process reviewer: one verdict 🟢 / 🟡 / 🔴 as a PR comment, findings as `file:line — fix` |
| [ilyakhov](./agents/ilyakhov.md) | Text editor in Maxim Ilyakhov's information style: the reader's point first, facts instead of judgments |
| [tufte](./agents/tufte.md) | Layout and data editor after Edward Tufte: structure first, tables instead of paragraphs with numbers |
| [matt-pocock](./agents/matt-pocock.md) | Matt Pocock on call: proofreads documents for agents (AGENTS.md, CLAUDE.md, skills, agent files) by his `writing-for-agents` skill for synonyms, tautology and contradictions, and names the route through his open skills for your situation |
| [sereja-ris](./agents/sereja-ris.md) | Guide to Personal Corp OS: sets it up on your machine, picks guides from sereja.tech and the @ris_ai channel for your question, retells what the vibecoders chat is discussing from messages you can read |

**Claude Code.** The plugin loads the agents; they appear in `/agents` as `personal-corp-os:<name>`. Call one in plain words: "have uncle-bob review PR 12".

**Codex and other harnesses.** Hand the file over as a role: "read `agents/uncle-bob.md` and review PR 12 by it".

## Other

### [Statusline](./statusline/)
Custom statusline showing costs, context usage, and git branch with color-coded indicators.

## Manual Installation

Skills are plain folders. Copy the whole skill directory so optional `references/`, `templates/`, and `examples/` are preserved. To share one skill folder across harnesses (Claude Code, Codex, OpenCode, Antigravity), keep originals in `.agents/skills/` (or `~/.agents/skills/` for personal skills) and symlink `.claude/skills -> ../.agents/skills` for Claude Code:

```bash
cp -r skills/<name> hq/.agents/skills/
```

### Migrating from personal-corp-skills

The repository was named `personal-corp-skills` until 2026-08-06. GitHub redirects the old links. The plugin identifier was renamed along with the repository, so remove the installed `personal-corp-skills` plugin via `/plugin` in Claude Code and install the new one using [Install](#install).

## По-русски

Personal Corp (Серёжа Рис, serejaris): открытый фреймворк и практикум по системам ИИ-агентов.

Personal Corp OS: открытые скиллы для Claude Code и Codex, шаблоны штаба и отделов с `AGENTS.md`, задачами и недельным ретро. Полная документация на русском лежит в [README.ru.md](README.ru.md).

Канонические страницы: [pc.vibecoding.phd](https://pc.vibecoding.phd/) · [sereja.tech/about](https://sereja.tech/about/).

Смена стека по годам: [docs/stack-migration-2025-2027.md](docs/stack-migration-2025-2027.md). Витрина живых проектов участников: шаблон PR [showcase.md](.github/PULL_REQUEST_TEMPLATE/showcase.md).

Разборы на [sereja.tech](https://sereja.tech/): [Отдел агентов: как у меня работают агенты](https://sereja.tech/otdel-agentov/), [Личная корпорация: кодекс компании из одного человека](https://sereja.tech/blog/lichnaya-korporatsiya/), [Как агент ведёт мои дела: daily, manager, retro](https://sereja.tech/kak-agent-vedet-dela/).

## Author

- Telegram: [@ris_ai](https://t.me/ris_ai) — AI development & vibecoding
- Blog & guides: [sereja.tech](https://sereja.tech/)
- YouTube: [@serejaris](https://www.youtube.com/@serejaris)
- [vibecoding.phd](https://vibecoding.phd)

## License

MIT

## Security

Please report secrets, private data exposure, or exploitable behavior privately.
See [SECURITY.md](SECURITY.md).
