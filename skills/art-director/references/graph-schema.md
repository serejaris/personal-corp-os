# Art Director: Graph Schema And Rendering Contract

Reference for Workflow steps 3 and 6 in [`SKILL.md`](../SKILL.md).

## Iteration Cluster Contract

Every style-search HTML preview page starts with a direction graph that answers:

- Where did this visual direction come from?
- What was the brief for each iteration?
- Which options were shown for that iteration?
- Which option was selected?
- What changed in the next brief because of that selection?
- What was carried forward, dropped, or turned into output?

Use `skills/art-director/assets/style-search-map-template.html` as the starter preview page when the host repo has no renderer yet. If a reusable host-repo renderer exists, record its path in the run log and use it as the local reference. A typical reusable setup is:

- proof page: `art-direction/<project>/vNN-dagre-full.html`;
- shared renderer/data shape: `art-direction/<project>/vNN-style-search-pages.js`;
- shared visual style: `art-direction/<project>/vNN-style-search-page.css`;
- graph runtime: a pinned dagre runtime, for example `@dagrejs/dagre@1.1.8`, when external network use is allowed by the host repo.

Serve preview pages through a local server:

```bash
python3 -m http.server 8080
```

Then open `http://127.0.0.1:8080/...`. If the preview page depends on a CDN and the network is blocked, report the blocker and keep the run in `blocked` or `needs-local-runtime` status. Store third-party library source only when the host repo policy explicitly allows vendored dependencies.

## Dagre Rendering Contract

Recommended solution: dagre computes the graph layout; the page renders the direction graph as static HTML/SVG with a detail panel.

Responsibilities:

- dagre: node coordinates and edge routing for the direction graph;
- page JavaScript: graph schema normalization, DOM/SVG rendering, click handlers and validation;
- HTML/CSS: readable node cards, status colors, horizontal scroll and detail panel;
- detail panel: shows the selected node's body text and image asset when available.

Use manual SVG layout only as a fallback or baseline. Use Mermaid for docs and quick sketches only when dense style-search history is not required.

Required graph semantics:

- root idea node;
- iteration cluster nodes;
- option nodes for each iteration;
- selected option connects to the next iteration cluster;
- unselected options remain leaves;
- production output nodes attach to the producing iteration cluster or selected option;
- visible labels use the iteration id, for example `V8-C`, so later readers can map image cards back to the run log.

Cluster schema:

```json
{
  "id": "v8",
  "title": "V8 - Selected direction expansion",
  "brief": "Expand user-liked directions from V7.",
  "looked_at": "V8-A, V8-B, V8-C, V8-D",
  "selected": "v8-c",
  "parent": "v7",
  "carry_forward": "V8-C: sharp typography, high-contrast palette, warning label rhythm.",
  "drop": "Soft abstract metaphors as the main cover style.",
  "feedback": {
    "target": "v8-c",
    "safe_summary": "Reviewer wants the sharp typography direction pushed further.",
    "interpretation": "Intensify type scale and warning-label rhythm in V9."
  },
  "options": [
    {"id": "v8-a", "title": "V8-A - Soft sculpture system", "status": "shown"},
    {"id": "v8-b", "title": "V8-B - Editorial grid poster", "status": "shown"},
    {"id": "v8-c", "title": "V8-C - Brutal manifesto", "status": "selected"},
    {"id": "v8-d", "title": "V8-D - Abstract gradient cover", "status": "rejected"}
  ],
  "image": "assets/v8-selected-directions/c-brutal-typography.png",
  "next": "v9",
  "terminal_status": "needs-feedback"
}
```

Required cluster fields:

- `id`
- `title`
- `brief`
- `looked_at`
- `options`
- `selected`
- `parent` when the cluster continues or forks a prior cluster
- `carry_forward`
- `drop`
- `feedback` when reviewer feedback exists
- `image` when a representative image exists
- `next` unless the cluster is terminal

Required option statuses:

- `selected`
- `rejected`
- `shown`
- `output`

Terminal status values:

- `selected-final`
- `needs-feedback`
- `blocked`
- `needs-local-runtime`
- `reset`
