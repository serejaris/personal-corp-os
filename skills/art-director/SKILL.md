---
name: art-director
description: >-
  Use when running an art-direction search in a media workspace: orchestrate
  iterative visual style searches with option prompts, dagre direction graphs,
  feedback loops, and direction selection.
---

# Art Director

Loop:

```text
brief -> references -> generation options -> HTML preview -> feedback -> next options -> selected direction
```

Use the host repo's image-generation instructions for single-image production and its format playbook for comics, albums, storyboards, or platform assets.

## Workspace Layout

Each search pass under `art-direction/<project>/` produces:

```text
art-direction/<project>/
  prompts/vNN/YYYY-MM-DD-vNN-<slug>-prompts.md
  process/vNN/YYYY-MM-DD-vNN-<slug>-log.md
  styles/YYYY-MM-DD-<style-system>.md
  assets/vNN-<slug>/<option-id>.png
  vNN-<slug>.html
```

First run setup:

```bash
mkdir -p art-direction/<project>/{prompts/v01,process/v01,styles,assets/v01-style-search}
cp skills/art-director/assets/style-search-map-template.html art-direction/<project>/v01-style-search.html
```

If `assets/style-search-map-template.html` is absent, create the same folders and build a local dagre HTML preview page from [`references/graph-schema.md`](references/graph-schema.md).

On continuation runs, increment `vNN` and link every new cluster to its parent decision (`iteration cluster -> options -> selected option -> next iteration cluster -> output`).

## Workflow

1. Read existing project files: `index.html`, latest `vNN-*.html`, `process/v*/`, `prompts/v*/`, `styles/`, and relevant `research/`.
2. State the active question: target style, artifact, audience, format, or campaign.
3. Define an iteration cluster per [`references/graph-schema.md`](references/graph-schema.md): incoming brief, 3-8 options, difference axes, selection criteria, and carry-forward scope.
4. Write prompts in `prompts/vNN/` with iteration id, option id, role, difference axis, prompt, negative prompt, and reject criteria.
5. Generate or collect assets via the host repo's approved path.
6. Build or update the dagre direction graph as the first visible section of `vNN-<slug>.html` per [`references/graph-schema.md`](references/graph-schema.md).
7. Record feedback in the direction graph and in `process/vNN/...log.md`.
8. Derive the next iteration from feedback: `feedback -> interpretation -> new option -> asset -> decision`.
9. Mark option nodes with canonical statuses (`selected`, `rejected`, `shown`, `output`), then run [`references/validation.md`](references/validation.md).

## HTML Preview Rules

- Place the direction graph as the first visible section after the header.
- Render every required cluster field and attach option nodes to their cluster (see [`references/graph-schema.md`](references/graph-schema.md)).
- Highlight selected option nodes and connect them to the next iteration cluster.
- Attach production output nodes to the cluster or selected option that produced them.
- Include a compact status legend, a current selection block once selected, and a next iteration block when follow-up options exist.
- Serve static HTML through a local HTTP server.
- Use the detail panel as the single image preview surface. Never add duplicate image cards or a second table below the graph.

## Feedback Loop

1. Write a redacted feedback summary in `process/vNN/...log.md`. Quote raw feedback only when safe for repo visibility and approved by the user.
2. Update the cluster's `feedback`, `carry_forward`, and `drop` fields.
3. Translate feedback into 1-3 design operations: keep, drop, intensify, soften, merge, split, resize, reframe, change format, change reference.
4. Add the next iteration cluster to the HTML direction graph before generating its assets.

Log format:

```md
## Feedback - YYYY-MM-DD HH:MM

Target node: `v12-03-operating-cards`

Safe summary:
> ...

Interpretation:
- Keep:
- Drop:
- Next option:
```

## Option Planning

Vary real design architecture across options: layout system, palette role, typography behavior, image medium, narrative metaphor, artifact format, density, target platform, and production layer (bitmap, HTML/CSS overlay, carousel, comic, storyboard, or other host-approved format).

Diversity gate:

- Plan 3-8 options.
- Cover at least three materially different axes.
- Reject plans where options differ only by palette, mood words, or adjectives.

## Selection

Record every selection operationally: selected node id, why it won, invariants to keep, elements to remove, next usage, and required next pass.

If the reviewer rejects the full pass, create a new root child named `reset` and log the failure mode before generating again.

## Privacy and Sources

- Keep private chats, private screenshots, auth secrets, billing or customer data, infra details, and private repo links out of prompts, preview pages, READMEs, and public logs.
- Use repo-relative paths in logs and examples.
- Record source URL, author or owner, access date, and usage boundary for public references.
- Log rights, license, or editorial-risk notes in the host repo run log for protected characters, brands, logos, or artist-style references.
