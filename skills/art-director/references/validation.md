# Art Director: Validation

Reference for Workflow step 9 in [`SKILL.md`](../SKILL.md).

Run the checks matching the pass:

```bash
test -f art-direction/<project>/vNN-<slug>.html
rg -n "dagre|style-tree-data|cluster|graph|node-details" art-direction/<project>/vNN-<slug>.html
test -f art-direction/<project>/process/vNN/YYYY-MM-DD-vNN-<slug>-log.md
test -f art-direction/<project>/prompts/vNN/YYYY-MM-DD-vNN-<slug>-prompts.md
rg -n "feedback|carry_forward|drop|selected|terminal_status" art-direction/<project>/vNN-<slug>.html
git diff --check
```

If the page loads dagre from a CDN, verify the pinned runtime:

```bash
curl -I -L --max-time 10 https://cdn.jsdelivr.net/npm/@dagrejs/dagre@1.1.8/dist/dagre.min.js
```

Serve the page locally per [`graph-schema.md`](graph-schema.md) and verify:

- the direction graph renders with non-zero node and edge counts
- clicking any node with an asset opens its description and image in the detail panel
- no duplicate option cards or tables appear below the graph
- the selected path connects across iterations
- every referenced asset path resolves or is marked pending
- canonical option statuses (`selected`, `rejected`, `shown`, `output`) are visible
- current selection and next iteration are clear from the page and run files
