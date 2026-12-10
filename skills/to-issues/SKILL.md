---
name: to-issues
description: Break a plan, spec, or PRD into independently-grabbable task files using tracer bullets.
disable-model-invocation: true
---

# To Issues

Break a plan into independently-grabbable task files using **tracer bullets**.

## Process

### 1. Gather context

Work from whatever is already in the conversation context. If `PRD.md` exists in the project folder root, read it in full. If the user points at another spec file, read that instead.

### 2. Explore the codebase (optional)

If you have not already explored the codebase, do so to understand the current state of the code. Task titles and descriptions should use the project's domain glossary vocabulary, and respect ADRs in the area you're touching.

Look for opportunities to prefactor the code to make the implementation easier. "Make the change easy, then make the easy change."

### 3. Draft tracer-bullet tasks

Break the plan into **tracer bullet** tasks. Each task is a thin vertical slice, NOT a horizontal slice of one layer.

<tracer-bullet-rules>

- Each task delivers a narrow but COMPLETE path through every layer (schema, API, UI, tests)
- A completed task is demoable or verifiable on its own
- Any prefactoring should be done first

</tracer-bullet-rules>

### 4. Quiz the user

Present the proposed breakdown as a numbered list. For each task, show:

- **Title**: short descriptive name
- **Depends on**: which other tasks (if any) must complete first
- **User stories covered**: which user stories this addresses (if the source material has them)

Ask the user:

- Does the granularity feel right? (too coarse / too fine)
- Are the dependency relationships correct?
- Should any tasks be merged or split further?

Iterate until the user approves the breakdown.

### 5. Write task files

For each approved task, create one markdown file under `tasks/` in the project folder.

- **Filename**: `NN-slug.md` where `NN` is `01`, `02`, … assigned in dependency order (blockers first, then dependents).
- **Slug**: lowercase words separated by hyphens, derived from the task title.

Use the task file template below.

<task-template>

# Title

Short descriptive title (same as the task name).

## What to build

A concise description of this tracer-bullet task. Describe the end-to-end behavior, not layer-by-layer implementation.

Avoid specific file paths or code snippets — they go stale fast. Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it here and note briefly that it came from a prototype. Trim to the decision-rich parts — not a working demo, just the important bits.

## Acceptance criteria

- [ ] Criterion 1
- [ ] Criterion 2
- [ ] Criterion 3

## Depends on

Paths relative to the project folder (e.g. `tasks/01-roster-ingest.md`) for prerequisite tasks, one per line, or `none` if the task can start immediately.

</task-template>