---
name: readme-generator
description: Use when creating or rewriting README.md for projects. Triggers on "write README", "create README", "update README". Creates human-focused documentation with proper structure.
---

# README Generator

Write human-focused `README.md` documentation in order: `Analyze -> Research -> Write`.

## Step 1: Analyze Project and Identify Type

Read `CLAUDE.md` or existing docs, package manifests (`package.json`, `pyproject.toml`, `Cargo.toml`), main entry points, and test files. Match the project to one `{project_type}`:

| Type | Key Sections |
|---|---|
| CLI Tool | Usage examples, Options table, Installation |
| Library/SDK | API overview, Quick start, Examples |
| Web App | Features, Quick start, Architecture diagram |
| Full-stack | Architecture, Quick start for both parts, Tech stack |
| AI/ML | Model info, GPU/system requirements, Examples |

Done when purpose, runtime, dependencies, entry points, features, and `{project_type}` are identified.

## Step 2: Research

Search for current README conventions matching `{project_type}`:

```text
mcp__exa__web_search_exa: "best practices README.md {year} {project_type}"
```

If Exa is unavailable, skip this step and note it in one line. Done when findings are gathered or Exa unavailability is noted.

## Step 3: Write README

Include every Essential section plus applicable Optional sections. Open the first screen with the problem and user value before install commands. Format external links as clean canonical Markdown links with anchors (no bare URLs, no UTM query strings inside README).

Essential (all projects):

```markdown
# Project Name

**One-line value proposition.**

Brief description (2-3 sentences max).

## Features
- Capability bullets focused on user value

## Quick Start
Minimal runnable steps (< 5 commands)

## Requirements
- Runtime versions
- System or disk requirements

## Usage
Runnable examples for common cases

## License
```

Optional by project type:

| Section | When to Include |
|---|---|
| Tech Stack | Non-trivial projects, full-stack apps (table format) |
| Screenshot or architecture diagram | Web apps, full-stack, complex systems |
| Project Structure | Open source repos expecting contributions |
| API Reference | Libraries, SDKs (or link to separate API docs) |
| Related Skills | Projects shipping Claude Code skills (`Skill \| Trigger \| What it does` table) |
| CLI Options | CLI tools (table format) |
| Configuration | Apps with config files |
| Known Limitations | Projects with material gotchas |

Done when `README.md` contains all Essential sections and all applicable Optional sections.

## Step 4: Commit

Commit and push `README.md` only when requested.

## Writing Rules

- Lead with user value instead of implementation details.
- Write short active-voice sentences formatted for scanning (bullets, tables, runnable code blocks).
- Link long API references instead of dumping them inline.
- List runtime/system requirements and keep Quick Start under 5 commands.

## Example Structure (Full-stack App)

````markdown
# Project Name

**One-line value proposition.**

Brief description.

## Features
- Feature 1
- Feature 2

## Quick Start
```bash
./start.sh
```

## Requirements
- OS/hardware
- Runtime versions

## Usage
Common workflows and commands.

## Tech Stack
| Layer | Stack |
|---|---|

## Architecture
```mermaid
flowchart LR
```

## Project Structure
```text
project/
├── ...
```

## Related Skills
| Skill | Trigger | What it does |
|---|---|---|

## Development
How to test and build.

## License
````
