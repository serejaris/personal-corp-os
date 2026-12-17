---
name: idea
description: >-
  Fast capture of ONE voiced idea into a provenance-tracked folder (`ideas/YYYY-MM-DD-{slug}/`)
  in your ideas repo with semantic INDEX.md dedup and optional GitHub Project mirror (`label:idea`).
  Triggers: "save this idea", "I have an idea", "log this idea", "/idea", "idea: ...",
  "запиши идею", "у меня идея", "зафиксируй идею". Not for bulk transcript mining or dated
  work tasks (use manager).
---

# Idea — Fast Single-Idea Capture

Pipeline: voice → provenance-tracked folder (source of truth) → optional GitHub Project issue mirror (pointer only). Self-contained; no external canon needed.
**Output language:** match user's language (natural Russian or English, never caveman prose).

## Out of Scope
- Bulk mining from transcripts/meetings → dedicated extraction skill.
- Dated work task with deadline → `manager` / issue tracker.

## Setup (in project `AGENTS.md` / `CLAUDE.md`)
```markdown
## Idea Config
- ideas_repo: ~/Projects/ideas
- default_author: Me
- mirror_enabled: false               # true → also set owner, ideas_repo_name, project_number
```
If `mirror_enabled: false`, skip Step 5 completely; the folder is still complete.

## Hard Rules
- **Max 1 question:** ask only if essence (what / for whom) is missing. Never ask about pricing, stack, risks, or form (`"issue / file / both?"` is forbidden — form is fixed). Gaps go into `next-steps.md`.
- **Status enum (`idea.md`):** `seedling` (new capture always), `exploring` (`market.md` filled), `building`, `live`, `parked`, `dropped` (reason in `next-steps.md`).
- **Provenance formats (`sources.md`, generic, no internal paths):** `meeting note — {who/where}, {date}` | `CRM card — {contact}, {date}` | `DM — {channel}, {date}` | `voice draft, {date}` | `{url}, {date}` | `direct /idea invocation, session, {date}`.

## Steps
1. **Resolve date:** run `date`; between `00:00–04:00`, "today" = previous calendar day.
2. **Semantic dedup via `INDEX.md`:** match by meaning, not string (open candidate `idea.md` if unsure).
   - **Match found:** append row to existing `sources.md`; bump `last_touch` and increment `sources_count` in `idea.md` (never edit `first_voiced`); if mirrored, comment `"voiced again: {date}, {context}"`; regenerate `INDEX.md`, commit, report, **STOP**.
3. **New idea folder `ideas/YYYY-MM-DD-{slug}/`:**
   - Slug: 3–5 word kebab-case by meaning (`live-sales-coach-b2b`, not `b2b-1`); date prefix never changes.
   - **`idea.md`:** frontmatter (`title`, `status: seedling`, `first_voiced_by`, `first_voiced`, `last_touch`, `sources_count: 1`) + `# {title}` + `## Essence` (1–2 sentences) + `## Raw wording` (verbatim `>` quote — never rewrite or overwrite) + optional `## Interpretation`.
   - **`sources.md`:** table `| Date | Who | Context | Reference |` with first sighting row.
   - **`market.md`:** minimal stub (`_Not researched yet..._`).
   - **`next-steps.md`:** `## Open questions` (unasked gaps) + `## What next`.
4. **Regenerate `INDEX.md` whole** from folders (never hand-edit rows): `# Ideas index`, `Updated: YYYY-MM-DD`, `## Active ideas` (`Slug | Status | First voiced | Sources count | Last touch`), `## Parked / dropped`, `## By status` counts.
5. **Optional GitHub mirror (`mirror_enabled: true` only):**
   - Title: `idea: {title}`; label: `idea` ONLY (never invent labels); body ≤10 lines: link to `ideas/{folder}/idea.md` + 1 Essence paragraph + status + 1 provenance line (never copy folder contents).
   - `url=$(gh issue create -R {owner}/{ideas_repo_name} --title "idea: {title}" --body "..." --label idea) && gh project item-add {project_number} --owner {owner} --url "$url"`.
   - On rename → update title; on `dropped` → close issue with reason.
6. **Commit & push** to private ideas repo: `feat: idea {slug}`.
7. **Report (1 line each):** folder path, issue `#N` + Project link (if mirrored).

## Red Flags — Stop
- Creating issue without folder, body >10 lines, asking a 2nd question, skipping `INDEX.md` dedup, skipping `item-add` (when mirrored) or commit, or overwriting verbatim raw wording.
