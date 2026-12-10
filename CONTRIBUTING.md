# Contributing

Repo rules and layout live in [AGENTS.md](AGENTS.md).

## Commits and Versioning

We use [Conventional Commits](https://www.conventionalcommits.org/) and [Semantic Versioning](https://semver.org/):

| Type | Purpose | Bump |
|---|---|---|
| `feat` | New skill, agent, or feature | MINOR (`1.x.0`) |
| `fix` | Bug fix | PATCH (`1.0.x`) |
| `docs` | Documentation only | none |
| `refactor` | Code or skill cleanup without behavior change | none |
| `chore` | Maintenance | none |

Append `!` after the type (`feat!: ...`) for breaking changes (MAJOR).

## Pull Requests

Follow the rules and validation checks in [AGENTS.md](AGENTS.md). Branch from `main`, keep changes focused, and add a line under `[Unreleased]` in `CHANGELOG.md` for user-facing changes.

## Adding a Skill

Create `skills/<skill-name>/SKILL.md` with YAML frontmatter (`name` matching folder name, concise `description` with trigger conditions), plus optional `references/`, `scripts/`, or `templates/` in the same folder.

## Style

- Script identifiers and code comments in English; user-facing script output and language matchers may match the skill's language.
- Public docs in both English (`README.md`) and Russian (`README.ru.md`).
- Keep skills focused on one job.

## Security

Report secrets or security issues privately via [SECURITY.md](SECURITY.md).
