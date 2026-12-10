---
name: art-director
description: >-
  Use when the work is an art-direction search for a media production workspace:
  orchestrate iterative visual style searches with option prompts, direction
  graphs, feedback loops, and final direction selection.
---

# Art Director

The skill coordinates this loop:

```text
brief -> references -> generation options -> HTML preview page -> feedback -> next options -> selected direction
```

For single-image production, use the host repo's image-generation or media-run instructions. For comic pages, albums, storyboards, or platform-specific assets, use the host repo's format-specific playbook when one exists.

## Default Output Shape

For a project under `art-direction/<project>/`, each serious search pass should leave:

```text
art-direction/<project>/
  prompts/vNN/YYYY-MM-DD-vNN-<slug>-prompts.md
  process/vNN/YYYY-MM-DD-vNN-<slug>-log.md
  styles/YYYY-MM-DD-<style-system>.md
  assets/vNN-<slug>/
    <option-id>.png
  vNN-<slug>.html
```

For a first run in an empty workspace, create the minimal folders before writing prompts:

```bash
mkdir -p art-direction/<project>/{prompts/v01,process/v01,styles,assets/v01-style-search}
cp skills/art-director/assets/style-search-map-template.html art-direction/<project>/v01-style-search.html
```

If the skill was installed without `assets/style-search-map-template.html`, create the same folders and write a simple local HTML preview page from the cluster schema in [`references/graph-schema.md`](references/graph-schema.md).

If the run continues an existing direction, increment `vNN` and make every new node point back to its parent decision.

Build an iteration-cluster direction graph:

```text
idea
  -> iteration cluster
      -> options
      -> selected option
      -> carry forward / drop
  -> next iteration cluster
      -> options
      -> selected option
      -> output
```

Keep the important path explicit: `iteration cluster -> options -> selected option -> next iteration cluster`.

## Workflow

1. Read the current project files: `index.html`, latest `vNN-*.html`, `process/v*/`, `prompts/v*/`, `styles/`, and relevant `research/`.
2. Identify the active question: what style, artifact, audience, format, or campaign is being decided.
3. Build an iteration cluster before generation (schema in [`references/graph-schema.md`](references/graph-schema.md)): incoming brief, 3-8 options, difference axes, expected selection criteria, and what may carry forward.
4. Write prompts in `prompts/vNN/`. Each prompt needs iteration id, option id, role, difference axis, prompt, negative prompt, and reject criteria.
5. Generate or collect assets through the host repo's approved image-generation path.
6. Create or update the HTML direction graph as the first section of `vNN-<slug>.html` per the rendering contract in [`references/graph-schema.md`](references/graph-schema.md).
7. Put image cards under the direction graph with anchors matching graph node ids.
8. Capture feedback as first-class nodes in the direction graph and in `process/vNN/...log.md`.
9. Create the next iteration from feedback: `feedback -> interpretation -> new option -> asset -> decision`.
10. Mark selected, rejected, paused, and next branches explicitly, then run the checks in [`references/validation.md`](references/validation.md).

## HTML Preview Page Rules

- The direction graph is the first visible section after the header.
- Every iteration cluster shows its required fields (see [`references/graph-schema.md`](references/graph-schema.md)).
- Options render as visible nodes attached to their iteration cluster.
- Selected option nodes are highlighted and visually connect to the next iteration cluster.
- Production outputs attach to the iteration cluster that produced them.
- The page includes a compact legend for status colors.
- The page includes a current selection block when a direction is selected.
- The page includes a next iteration block when feedback has created follow-up options.
- The page is static HTML and is previewed through a local server.
- Every node with a representative image opens that image in a detail panel or links to a visible image card.

Avoid duplicating the same graph nodes immediately below as cards or a second table. Add a legend, selected detail, or next-iteration block only when it answers a different question.

## Feedback Loop

When feedback arrives after a preview page:

1. Record a redacted feedback summary in `process/vNN/...log.md`.
2. Quote raw feedback only when the source is safe for the repo visibility and the user has allowed it.
3. Add or update the iteration cluster's `feedback`, `carry_forward`, and `drop` fields.
4. Convert the feedback into 1-3 direct design operations: keep, drop, intensify, soften, merge, split, resize, reframe, change format, change reference.
5. Create the next iteration cluster with the changed brief and options.
6. Generate the next options set after the new cluster is visible in the HTML direction graph.

Comment log format:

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

## Option Planning Rules

A good options set varies real design architecture:

- layout system;
- palette role;
- typography behavior;
- image medium;
- narrative metaphor;
- artifact format;
- density;
- target platform;
- production layer: bitmap image, HTML/CSS overlay, carousel, comic, video storyboard, or another host-approved format.

Diversity gate:

- Use 3-8 options.
- Cover at least three materially different axes across the set.
- Fail the plan if options differ only by palette, mood words, or adjectives.

## Selection Rules

Record selection as an operational decision:

- selected node id;
- why it won;
- what stays invariant;
- what must be removed;
- where the direction will be used next;
- required next asset or generation pass.

If the reviewer rejects the whole pass, make a new root child named `reset` and record the failure mode before generating again.

## Privacy And Source Rules

- Keep private chats, private screenshots, auth material, billing records, customer records, infrastructure details, and non-public repository links out of prompts, preview pages, READMEs, and public logs.
- Use repo-relative paths in run logs and examples.
- Public references need source URL, author or owner, access date, and a usage boundary.
- Exact protected characters, brands, logos, or artist-style references need explicit rights, license, or editorial-risk notes in the host repo run log.
