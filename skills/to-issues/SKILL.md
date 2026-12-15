---
name: to-issues
description: Break a PRD or spec into vertical dev task slices (tasks/NN-slug.md) using tracer bullets.
disable-model-invocation: true
---

# To Issues

Scope: dev task slices inside a code repository (`tasks/NN-slug.md`), separate from HQ `daily` files (`tasks/YYYY-MM-DD.md`).

## Process

### 1. Gather context

Use the current conversation context. Read `PRD.md` at the repo root if present, or read the spec file specified by the user.

### 2. Explore the codebase

Mandatory unless this repo was already explored in the current session. Inspect the current code, follow the project domain glossary, respect ADRs in touched areas, and identify prefactoring needed before feature work.

### 3. Draft tracer-bullet tasks

Split the spec into thin vertical slices, not horizontal single-layer tasks:
- Each task delivers a narrow end-to-end path across every needed layer (schema, API, UI, tests)
- Each completed task is independently verifiable or demoable
- Order prefactoring tasks first

### 4. Quiz the user

Present the proposed breakdown as a numbered list showing for each task:
- **Title**: short descriptive name
- **Depends on**: prerequisite tasks, if any
- **User stories covered**: matching user stories from the spec, if present

Ask the user whether granularity, dependencies, and task boundaries (merges or splits) look right. Iterate until approved.

### 5. Write task files

For each approved task, write one markdown file under `tasks/` in the repo:
- **Filename**: `NN-slug.md`, with `NN` numbered `01`, `02`, and up in dependency order (blockers first)
- **Slug**: lowercase hyphenated words from the title

<task-template>

# Title

Short descriptive title matching the task name.

## What to build

Concise end-to-end behavior of this tracer-bullet slice, not layer-by-layer instructions.

Avoid specific file paths or code snippets that go stale. Exception: if a prototype produced a snippet encoding a decision more precisely than prose (state machine, reducer, schema, type shape), inline only the decision-rich excerpt and note it came from a prototype.

## Acceptance criteria

- [ ] Criterion 1
- [ ] Criterion 2
- [ ] Criterion 3

## Depends on

Repo-relative paths to prerequisite task files (e.g. `tasks/01-roster-ingest.md`), one per line, or `none`.

</task-template>
