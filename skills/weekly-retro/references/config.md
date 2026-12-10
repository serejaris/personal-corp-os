# Weekly Retro Config

Define these fields in `AGENTS.md` / `CLAUDE.md` before Phase 1. Run `corp-doctor` to generate or repair config, or add manually.

## Shared Agent Operations Config

Use the shared `Agent Operations Config` block defined in [weekly-planning](../../weekly-planning/SKILL.md#setup) for:

- `repos`: repositories to scan for commits
- `owner`: GitHub username or org for issue search
- `project_id`: GitHub Project ID where `W{NN}` issues land
- `retro_log_path`: directory holding `W{NN}.md` and `W{NN}-outcomes.md` (default `retros/`)
- `routing`: task routing table mapping work types to repos
- `areas`: the seven Work Areas shared by retro, planning, and the optional visual weekly board

## Retro-Specific Additions

Add this section alongside `Agent Operations Config` in `AGENTS.md` / `CLAUDE.md`:

```markdown
## Weekly Retro Config

### Canonical files (single source of truth)
Authoritative data files the agent checks before writing numbers:
- data.md: prices, revenue, historical totals
- product.md: current offers
- insights.md: strategic conclusions

### Retro artifacts
Two files per week live in `retro_log_path` (default `retros/`):
- `W{NN}.md`: interview log and final summary
- `W{NN}-outcomes.md`: outcomes scorecard written by weekly-planning and scored by weekly-retro

### Optional interview topics
Ordered topics checked after scorecard gaps (customize to your business):
1. Product delivery
2. Sales and pipeline
3. Calendar events
4. New initiatives
5. Research and strategy
6. Open question
```
