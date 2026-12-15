# Art Director: Graph Schema and Rendering Contract

Reference for Workflow steps 3 and 6 in [`SKILL.md`](../SKILL.md).

## Iteration Cluster Contract

Every HTML preview page starts with a direction graph showing where the visual direction started, each iteration's brief, shown options, selected option, what changed in the next brief, and what carried forward, dropped, or shipped as output.

Start from `skills/art-director/assets/style-search-map-template.html` when the host repo has no renderer. If the host repo has a reusable renderer, record its path in the run log and use it. Typical reusable files:

- proof page: `art-direction/<project>/vNN-dagre-full.html`
- shared renderer and data shape: `art-direction/<project>/vNN-style-search-pages.js`
- shared CSS: `art-direction/<project>/vNN-style-search-page.css`
- graph runtime: pinned dagre (`@dagrejs/dagre@1.1.8`) when external CDN access is allowed

Serve preview pages locally:

```bash
python3 -m http.server 8080
```

Open `http://127.0.0.1:8080/...`. If the page depends on a CDN and the network is unavailable, stop and mark the run `blocked` or `needs-local-runtime`. Vendor third-party library source only when host repo policy allows it.

## Dagre Rendering Contract

Dagre computes node coordinates and edge routing. The page renders static HTML/SVG with a detail panel.

Responsibilities:

- dagre: node coordinates and edge routing
- page JavaScript: schema normalization, DOM/SVG rendering, click handlers, validation
- HTML/CSS: readable node cards, status colors, horizontal scroll, detail panel
- detail panel: single preview surface showing the clicked node's text and image asset

Do not hand-code manual SVG layout when CDN is unavailable. Stop in `blocked` or `needs-local-runtime` status instead.

Required graph semantics:

- root idea node
- iteration cluster nodes
- option nodes attached to each cluster
- selected option connected to the next iteration cluster
- unselected options left as leaves
- production output nodes attached to the producing cluster or selected option
- visible node labels include the iteration id (for example `V8-C`) so readers can trace nodes back to the run log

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

- `id`, `title`, `brief`, `looked_at`, `options`, `selected`, `carry_forward`, `drop`
- `parent` when continuing or forking a prior cluster
- `feedback` when reviewer feedback exists
- `image` when a representative image exists
- `next` unless the cluster is terminal

Canonical option statuses:

- `selected`
- `rejected`
- `shown`
- `output`

Terminal cluster statuses:

- `selected-final`
- `needs-feedback`
- `blocked`
- `needs-local-runtime`
- `reset`
