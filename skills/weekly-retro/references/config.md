# Weekly Retro Config

Define these fields in your project's `CLAUDE.md` before Phase 1.

## Shared Agent Operations Config

Use the shared `Agent Operations Config` block defined in [weekly-planning](../weekly-planning/SKILL.md#setup) for:

- `repos` (repositories to scan for commits)
- `owner` (GitHub username or org for issue search)
- `project_id` (GitHub Project ID where retro issues land)
- `routing` (task routing table mapping work types to repos)
- `areas` (the seven Work Areas used by retro, planning, and the living weekly page)

## Retro-Specific Additions

Add these retro-specific sections alongside the shared config in `CLAUDE.md`:

```markdown
## Weekly Retro Config

### Canonical files (single source of truth)
Files that hold authoritative data — agent must check these before writing numbers:
- data.md — prices, revenue, historical totals
- product.md — current offers
- insights.md — strategic conclusions

### Retro log path
Where retro artifacts are saved. Two files per retro live here:
- `WNN.md` — interview log + final summary
- `WNN-outcomes.md` — outcomes scorecard (planned outcomes vs evidence)

Example:
- retro_log_path: docs/retro/

### Interview topics (customize to your business)
Ordered list of areas to cover:
1. Product delivery
2. Sales / pipeline
3. Calendar events
4. New initiatives
5. Research / strategy
6. Open question
```
