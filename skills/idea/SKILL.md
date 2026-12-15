---
name: idea
description: >-
  Capture ONE new idea the user voices: "save this idea", "/idea", "запиши идею".
  NOT for mining transcripts/meetings or dated work tasks (use manager).
---

# Idea

Capture a single voiced idea into a provenance-tracked folder in `<ideas_repo>` and optionally mirror it as a GitHub Project issue. The folder is the source of truth.

Out of scope: bulk extraction from transcripts or threads, and dated tasks with deadlines (use `manager`).

## Setup

Define once in the project's `CLAUDE.md`:

```markdown
## Idea Config

### Ideas repo path
- ideas_repo: ~/Projects/ideas

### Default author
- default_author: Me

### GitHub mirror (optional)
- mirror_enabled: false
- owner: your-github-handle               # only if mirror_enabled: true
- ideas_repo_name: ideas                  # only if mirror_enabled: true
- project_number: <your Project number>   # only if mirror_enabled: true
```

## Question Budget

Ask at most one short question, only when the idea's core ("what" and "for whom") cannot be extracted from the prompt. Never ask about pricing, mechanics, risks, tech stack, or storage format. Write open questions into `next-steps.md`.

## Status Enum

Values for `status` in `idea.md` frontmatter (fresh ideas always start as `seedling`):

- `seedling`: voiced, not yet worked on
- `exploring`: initial research gathered in `market.md`
- `building`: landing, pilot, or prototype in progress
- `live`: public artifact shipped
- `parked`: set aside, reason in `next-steps.md`
- `dropped`: closed, reason in `next-steps.md`

## Provenance Formats (`sources.md`)

Every idea needs at least one row. Use generic source labels without internal paths:

| Source kind | Format |
|---|---|
| Meeting note | `meeting note: {who/where}, {date}` |
| CRM card | `CRM card: {contact}, {date}` |
| DM | `DM: {channel}, {date}` |
| Voice draft (solo) | `voice draft, {date}` |
| Reading / web | `{url}, {date}` |
| Direct capture | `direct /idea invocation, session, {date}` |

## Steps

1. **Resolve date:** run `date`. Between 00:00 and 04:00, treat "today" as the previous calendar day.
2. **Dedup semantically:** read `<ideas_repo>/INDEX.md` and compare by meaning (for example "agent advisory board" matches `advisory-agent-grounded-data`). Open candidate `idea.md` files if unsure.
   - If matched (repeat sighting): append a row to that folder's `sources.md`, bump `last_touch` and increment `sources_count` in `idea.md` (leave `first_voiced` unchanged), add a one-line comment on the issue mirror if enabled (`voiced again: {date}, {context}`), regenerate `INDEX.md`, commit and push (matching Step 6), report, and stop without creating a new folder.
3. **Create new folder:** `<ideas_repo>/YYYY-MM-DD-{slug}/` using the four templates below.
   - Slug: 3-5 kebab-case words describing meaning (for example `live-sales-coach-b2b`). Keep the first-capture date prefix permanent.
   - `idea.md`: set `status: seedling`, `first_voiced_by` (config `default_author` unless specified), a 1-2 sentence Essence, and verbatim Raw wording. Put any interpretation in its own section.
   - `sources.md`: one row for this sighting.
   - `market.md`: optional stub until `exploring`.
   - `next-steps.md`: open questions and next actions.
4. **Regenerate `INDEX.md`:** rewrite the whole file from existing `<ideas_repo>/YYYY-MM-DD-{slug}/` folders (never hand-edit single rows).
5. **Mirror to GitHub Project (optional):** only when `mirror_enabled: true`, create the issue and add it to the project board per Project Mirror below.
6. **Commit and push** to `<ideas_repo>`: `feat: idea {slug}` (invoking `/idea` grants consent to commit and push to the private ideas repo).
7. **Report:** one line per item showing folder path plus issue `#N` and Project link when mirrored.

## Template Files

Create inside `<ideas_repo>/YYYY-MM-DD-{slug}/`:

`idea.md`:

```markdown
---
title: {short human title}
status: seedling
first_voiced_by: {default_author}
first_voiced: {YYYY-MM-DD}
last_touch: {YYYY-MM-DD}
sources_count: 1
---

# {title}

## Essence
{1-2 sentences: what it is and for whom.}

## Raw wording
> {verbatim wording as voiced, never paraphrased}

## Interpretation (optional)
{optional expansion outside Raw wording}
```

`sources.md`:

```markdown
# Sources

| Date | Who | Context | Reference |
|---|---|---|---|
| {YYYY-MM-DD} | {default_author} | first voiced | direct /idea invocation, session, {YYYY-MM-DD} |
```

`market.md`:

```markdown
# Market

_Not researched yet. Fill when status moves to `exploring`: analogues, demand signals, fit._
```

`next-steps.md`:

```markdown
# Next steps

## Open questions
- {unasked gaps: mechanics, pricing, audience, stack}

## What next
- {landing, brainstorm, park, or close, blank if undecided}
```

## `INDEX.md` Format

```markdown
# Ideas index

Updated: {YYYY-MM-DD}

## Active ideas
| Slug | Status | First voiced | Sources count | Last touch |
|---|---|---|---|---|
| live-sales-coach-b2b | seedling | 2026-05-01 | 1 | 2026-05-01 |

## Parked / dropped
| Slug | Status | First voiced | Last touch |
|---|---|---|---|

## By status
- seedling: N
- exploring: N
- building: N
- live: N
- parked: N
- dropped: N
```

## Project Mirror (Optional)

Active only when `mirror_enabled: true`. One issue per folder in `{owner}/{ideas_repo_name}`, added to the Project view filtered by `label:idea`:

- **Title:** `idea: {title}`
- **Label:** `idea` only
- **Body:** link to `{folder}/idea.md`, one Essence paragraph, status, and one provenance line

```bash
url=$(gh issue create -R {owner}/{ideas_repo_name} \
  --title "idea: {title}" \
  --body "{body: link + essence + status + provenance}" \
  --label idea)

gh project item-add {project_number} --owner {owner} --url "$url"
```

Lifecycle updates: rename updates issue title, `dropped` closes the issue with a reason comment, and repeat sightings append a one-line comment without opening a new issue.
