# D3 Patterns for `html-draft`

Use D3 when geometry is non-orthogonal, computed, or too large to place by hand.

## Pattern 1: Explicit Nodes and Links (Architecture)

```javascript
const svg = d3.select('#d3-diagram');
const nodes = [
  { id: 'api',    x: 100, y: 100, label: 'API'    },
  { id: 'worker', x: 400, y: 100, label: 'Worker' },
  { id: 'db',     x: 250, y: 280, label: 'DB'     },
];
const links = [
  { source: 'api',    target: 'worker', style: 'solid'  },
  { source: 'api',    target: 'db',     style: 'solid'  },
  { source: 'worker', target: 'db',     style: 'dashed' },
];
const byId = Object.fromEntries(nodes.map(n => [n.id, n]));

// arrow marker
svg.append('defs').append('marker')
  .attr('id', 'arrow').attr('viewBox', '0 -5 10 10')
  .attr('refX', 8).attr('refY', 0).attr('markerWidth', 6).attr('markerHeight', 6)
  .attr('orient', 'auto')
  .append('path').attr('d', 'M0,-4L8,0L0,4').attr('fill', '#0f172a');

// links
svg.selectAll('line').data(links).enter().append('line')
  .attr('x1', d => byId[d.source].x).attr('y1', d => byId[d.source].y)
  .attr('x2', d => byId[d.target].x).attr('y2', d => byId[d.target].y)
  .attr('stroke', '#0f172a').attr('stroke-width', 1)
  .attr('stroke-dasharray', d => d.style === 'dashed' ? '4 3' : null)
  .attr('marker-end', 'url(#arrow)');

// nodes
const g = svg.selectAll('g.node').data(nodes).enter().append('g')
  .attr('transform', d => `translate(${d.x - 50}, ${d.y - 18})`);
g.append('rect').attr('width', 100).attr('height', 36)
  .attr('fill', '#fff').attr('stroke', '#0f172a').attr('stroke-width', 1);
g.append('text').attr('x', 50).attr('y', 22)
  .attr('text-anchor', 'middle').attr('font-size', 12)
  .attr('font-family', 'system-ui').text(d => d.label);
```

## Pattern 2: Tree Layout (Hierarchies)

Use `d3.hierarchy()` with `d3.tree()` for parent/child component maps and org charts. Keep flat rectangular node styling instead of rounded defaults.

## Pattern 3: DAG / Flow

Use `d3-dag` (optional) or manual topological placement. Below 15 nodes, hand-place coordinates for tighter alignment.

## Pattern 4: Sankey Volumes

Use `d3-sankey` (`https://cdn.jsdelivr.net/npm/d3-sankey@0.12`) in grayscale when flow volumes matter.

## Restrictions

- No force-directed simulations (diagrams are static engineering specs).
- No zoom, pan, tooltips, or hover popups unless the user explicitly requested interactivity.
