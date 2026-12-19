# personal-corp-os

Public plugin repository for Claude Code and Codex: `skills/`, `agents/`, `templates/`, `experimental/`, and `statusline/`.

## Rules

- Open a GitHub issue before any change (including review fixes) and reference it with `Refs #N` in commits and PRs.
- Keep `README.md` and `README.ru.md` in sync whenever you add, remove, or rename a skill or agent.
- Folder rules (`AGENTS.md`) override general plugin skills: folder skills live in visible `skills/` (no symlinks, Windows-safe) with `disable-model-invocation: true` and are routed explicitly by the folder's `AGENTS.md`.
- Keep private paths, credentials, personal workspace logs, and customer data out of this public repo, issues, and PRs.
- Confirm with the repo owner before deleting an active skill folder in `skills/`.
- Run `.github/workflows/validate.yml` checks (`python3 scripts/validate_repo.py`, `python3 scripts/test_weekly_rhythm.py`, `python3 scripts/test_core_skills.py`, `git diff --check`) before opening a PR.

## Layout

| Path | Role |
|---|---|
| `skills/<name>/SKILL.md` | Active plugin skills (`name` matches folder) |
| `agents/<name>.md` | Plugin agent roles |
| `templates/` | HQ and department starter folders |
| `experimental/skills/` | Skills in trial, excluded from the active plugin list |
| `statusline/` | Custom Claude Code statusline script |

## Releases

Versioning and commit conventions live in [CONTRIBUTING.md](CONTRIBUTING.md). Before tagging a release:

1. Bump `version` in `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, and `.codex-plugin/plugin.json`, and update `CHANGELOG.md`.
2. Run `python3 scripts/validate_repo.py`, `python3 scripts/test_weekly_rhythm.py`, `python3 scripts/test_core_skills.py`, `claude plugin validate .claude-plugin/marketplace.json`, and `git diff --check`.
3. Verify clean Codex install in a temporary `HOME` (`codex plugin marketplace add . && codex plugin add personal-corp-os@personal-corp-os`).
4. Tag `vX.Y.Z`, push commits and tags, and publish the release via `gh release create`.
