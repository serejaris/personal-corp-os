# Art Director: Validation

Reference for Workflow step 10 in [`SKILL.md`](../SKILL.md).

Run the narrow checks that match the pass:

```bash
test -f art-direction/<project>/vNN-<slug>.html
rg -n "dagre|style-tree-data|cluster|graph|node-details" art-direction/<project>/vNN-<slug>.html
test -f art-direction/<project>/process/vNN/YYYY-MM-DD-vNN-<slug>-log.md
test -f art-direction/<project>/prompts/vNN/YYYY-MM-DD-vNN-<slug>-prompts.md
rg -n "feedback|carry_forward|drop|selected|terminal_status" art-direction/<project>/vNN-<slug>.html
git diff --check
```

If the preview page uses an external CDN, also check the pinned runtime:

```bash
curl -I -L --max-time 10 https://cdn.jsdelivr.net/npm/@dagrejs/dagre@1.1.8/dist/dagre.min.js
```

For local visual review, serve the preview page as described in [`graph-schema.md`](graph-schema.md) and verify:

- the direction graph renders;
- every graph node with an asset links to a visible image card;
- clicking a node opens its description and image in the detail panel;
- node count and edge count are greater than zero;
- the selected path exists;
- every referenced asset path resolves or is marked as pending;
- selected, rejected, and next states are visible;
- the current selection and next iteration are understandable from files.
