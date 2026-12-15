---
name: claude-md-writer
description: Use when creating or refactoring CLAUDE.md files to keep them concise, structured, and backed by modular .claude/rules/ files.
---

# CLAUDE.md Writer

Create and refactor `CLAUDE.md` files following Anthropic best practices.

## Rules

- **Size scale:** target `< 200` lines for `CLAUDE.md` (loads on every request). Split task-specific content into `.claude/rules/` once `CLAUDE.md` exceeds `300` lines. Keep each `.claude/rules/*.md` file `< 500` lines and scope it with `paths:` frontmatter.
- **Priority order:** place critical build or data constraints at the top of `CLAUDE.md`.
- **Database split:** keep a short 3-line DB table summary in `CLAUDE.md` and put detailed SQL queries, full schema, and migrations in `.claude/rules/database.md`.
- **No linting rules in docs:** enforce formatting and style in ESLint, Prettier, or Biome configs.
- **Pointers over copies:** use `@file` imports (relative `@docs/file.md` or home `@~/path/file.md`, max depth 5 hops) instead of pasting code or long docs.
- **Positive rules:** state the target action ("Use Y instead of X") rather than bare prohibitions.

## Memory Hierarchy

Loaded from highest (1) to lowest (5) priority (inspect with `/memory`):

| Priority | Type | Location |
|---|---|---|
| 1 | Enterprise | `/Library/Application Support/ClaudeCode/CLAUDE.md` |
| 2 | Project | `./CLAUDE.md` or `./.claude/CLAUDE.md` |
| 3 | Rules | `./.claude/rules/*.md` (conditional via `paths:`) |
| 4 | User | `~/.claude/CLAUDE.md` |
| 5 | Local | `./CLAUDE.local.md` (gitignored personal settings) |

## What Goes Where

| Content | Location |
|---|---|
| Project summary, critical constraints (top), quick-start commands | `CLAUDE.md` |
| Architecture table, one-line key patterns, tech stack | `CLAUDE.md` |
| Database table summary (3 lines max) | `CLAUDE.md` |
| Detailed SQL queries, full schema, migrations | `.claude/rules/database.md` |
| Deployment, API conventions, Git workflow, integrations | `.claude/rules/{domain}.md` |
| Feature-specific docs | Co-located with feature code |
| Personal preferences (verbosity, test cadence, worktree path) | `CLAUDE.local.md` (gitignored) |
| Code formatting and lint rules | `.eslintrc` / `biome.json` |

## Structure Template

```markdown
# Project Name

One-line description.

## Commands

- `npm run dev` - Development
- `npm run build` - Production
- `npm run test` - Tests

## Architecture

| Path | Purpose |
|---|---|
| `lib/` | Core logic |
| `app/api/` | API routes |

## Key Patterns

- **Pattern Name:** one-line explanation.

## Database (if applicable, 3 lines max)

| Table | Key Fields |
|---|---|
| `users` | `id`, `email`, `role` |

## Modular Docs

See `.claude/rules/` for `database.md` (queries, full schema) and `deploy.md`.

## Tech Stack

Next.js 15, PostgreSQL, TypeScript
```

## Path-Specific Rules (`paths:`)

Quote glob patterns for YAML safety so rules load only for matching files:

```markdown
---
paths: "src/api/**/*.ts"
---

# API Rules

- Validate every endpoint input.
- Return the standard error envelope.
```

| Pattern | Matches |
|---|---|
| `**/*.ts` | All `.ts` files anywhere |
| `src/**/*` | All files under `src/` |
| `*.md` | Markdown in project root |
| `src/components/*.tsx` | Components in one folder |
| `src/**/*.{ts,tsx}` | Multiple extensions |
| `{src,lib}/**/*.ts, tests/**/*.test.ts` | Multiple directories |

## Workflow: New Project

1. Run `/init` to generate a baseline `CLAUDE.md`.
2. Trim filler and move critical constraints to the top.
3. Put domain details (SQL queries, deployment, API specs) in `.claude/rules/`.
4. Keep `CLAUDE.md` under `200` lines.

## Workflow: Refactor Existing

1. Count lines. Above `300` lines, split toward the `< 200` line target.
2. Extract task-specific sections into `.claude/rules/` (`database.md`, `deploy.md`, `api.md`, `messaging.md`).
3. Replace copied docs and code snippets with `@file` imports.
4. Keep only cross-cutting facts and a 3-line DB table summary in `CLAUDE.md`.
