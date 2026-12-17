---
name: corp-doctor
description: >-
  Single entry point for Personal Corp operating loop: diagnose and repair HQ/department
  drift, create a new local or private GitHub corp-* department (with ready templates for
  corp-research and corp-it, .gitignore, CONTEXT.md, harness symlinks, and dept skills),
  route tasks to owner repos, or bootstrap HQ from scratch. Triggers: "corp doctor",
  "corp-new", "/corp-new", "почини контур", "заведи отдел", "создай отдел", "новый отдел",
  "куда положить задачу", "настрой штаб", "проверь операционку".
---

# Corp Doctor

Single entry point for the Personal Corp loop: diagnose, repair, create department (Level 1 local or Level 2 private GitHub), route task, or bootstrap from scratch. Inspect before changing; never write department rules on the user's behalf.
**Output language:** match user's language (natural Russian or English, never caveman prose).

## Phase 0 — Menu
Show menu first and wait for choice before reading or creating files:
```text
1. Diagnose — inspect HQ, tasks, and departments (read-only)
2. Repair — fix agreed gaps from Diagnose
3. New department — create corp-<domain> next to HQ (local or private GitHub) + two-way link
4. Route task — pick owner repo/department for an issue
5. Build from scratch — install HQ, rules, tasks, first department, rhythm
("all" = 1 + 2)
```
If user already stated intent (e.g. "create a sales department"), name the chosen item aloud and skip menu.

## 1. Diagnose (Read-Only)
Audit and return a table (`Item | Status: exists/missing/drift | Fix`):
- **HQ:** `AGENTS.md` (rules, boundaries, dept map), `CLAUDE.md` linked/imported to same rules, `me.md` owner file, tasks entry point, dept map matches sibling `corp-*` folders.
- **Ops layer:** single task source (local `tasks/` or GitHub Issues), zero duplicated truth across files, no closed tasks left active in plans.
- **Departments:** every mapped `corp-*` exists and is readable, has `AGENTS.md` + `CONTEXT.md` + `.gitignore` + `tasks/`, links back to `../<HQ>`, no orphan domain.
Stop after report; ask whether to repair.

## 2. Repair
Fix ONLY agreed gaps from Phase 1:
1. Show plan (`file | change | why`) and wait for confirmation.
2. Apply changes one by one (never bundle unrelated edits, never rewrite wording for style).
3. Re-run Diagnose and show closed gaps.

## 3. New Department (Level 1 Local + Optional Level 2 GitHub)
Create a department only when work repeats. Commands below target macOS/Linux; use PowerShell equivalents on Windows.

### 3.1 Locate HQ
```sh
for d in . ./hq .. ../hq ~/Projects/hq ~/hq; do
  { [ -e "$d/me.md" ] || [ -e "$d/stack/harness.md" ]; } && (cd "$d" && pwd -P)
done | sort -u
```
- 1 match → `HQ`, parent dir = `ROOT`. Multiple → ask in 1 line. Inside existing dept → follow `../<HQ>` in its rules. None → run Phase 5 first.

### 3.2 Name, Preflight & Ready Templates
- Collect missing inputs: department name, domain, and (if GitHub repo requested) GitHub owner/org (`OWNER`).
- Slug: lowercase ASCII `corp-<domain>` (propose English slug if user named domain in Russian).
- **Read-only preflight:** verify `$ROOT/$SLUG` is free, domain is not already owned in HQ map, and if GitHub requested verify repo `$OWNER/$SLUG` does not exist (`gh repo view "$OWNER/$SLUG"`). Show preflight results + dry-run plan (exact files/repo to create) and wait for confirmation before writing.
- If folder already exists: skip scaffold, add only missing `tasks/`, `.gitignore` (append missing lines only, keep user's lines), `CONTEXT.md`, glossary section in `AGENTS.md`, two-way link (3.5), and verify (3.6).
- **Ready templates** inside `<this-skill-dir>/templates/`:
  - `templates/corp-research/` — research/intel: 8 rules, `INDEX.md`, `tags.md`, dept skill `corp-research`.
  - `templates/corp-it/` — IT/devices/servers/access: 10 rules, `CONTEXT.md`, `agents/engineer.md`, `devices/README.md`, skills `device-inventory` (macOS/Linux read-only snapshots) + `machine-access`.
  - If domain matches, ask in 1 line: use ready template or blank skeleton?

### 3.3 Scaffold (After Confirmation)
```sh
SLUG=corp-<domain>; D="$ROOT/$SLUG"; C="<skill-dir>/templates/common"
mkdir -p "$D/.agents/skills" "$D/.claude" "$D/tasks"
touch "$D/tasks/.gitkeep"
ln -s AGENTS.md "$D/CLAUDE.md"
ln -s ../.agents/skills "$D/.claude/skills"
cp "$C/gitignore" "$D/.gitignore"
sed "s|<slug>|$SLUG|g" "$C/CONTEXT.md" > "$D/CONTEXT.md"
git -C "$D" init -b main
```
- **Windows links:** `CLAUDE.md` contains single line `@AGENTS.md`; skill folder uses `cmd /c mklink /J .claude\skills .agents\skills`.
- **`.gitignore` first:** blocks `.env`, keys, video/audio/Zoom recordings, archives (>50 MB rule prevents commit loops).
- **Blank skeleton `$D/AGENTS.md`:** `# <slug>`, link to `../<HQ>`, `## Purpose` (placeholder), `## Canon` (placeholder), `## Glossary` (`CONTEXT.md` — read before work, update on agreed terms; fill terms user already stated, never invent), `## Tasks` (`tasks/`), `## Boundaries` (no secrets/media >50 MB, no copying dept files, no duplicating HQ map), `## Check` (`git diff --check`). `$D/README.md`: 1-line domain summary pointing to `AGENTS.md`.
- **From `templates/corp-research/`:**
  ```sh
  T="<skill-dir>/templates/corp-research"
  cp "$T/INDEX.md" "$T/tags.md" "$D/"
  sed "s|<HQ>|$(basename "$HQ")|g" "$T/AGENTS.md" > "$D/AGENTS.md"
  mkdir -p "$D/.agents/skills/corp-research"
  cp "$T/skills/corp-research/SKILL.md.tmpl" "$D/.agents/skills/corp-research/SKILL.md"
  ```
- **From `templates/corp-it/`:** copy `agents/` and `devices/` to `$D/` (department root) and `skills/.` to `$D/.agents/skills/`:
  ```sh
  T="<skill-dir>/templates/corp-it"
  sed "s|<HQ>|$(basename "$HQ")|g" "$T/AGENTS.md" > "$D/AGENTS.md"
  sed "s|<slug>|$SLUG|g" "$T/CONTEXT.md" > "$D/CONTEXT.md"
  cp -R "$T/agents" "$T/devices" "$D/"
  cp -R "$T/skills/." "$D/.agents/skills/"
  find "$D/.agents/skills" -name 'SKILL.md.tmpl' | while read -r f; do mv "$f" "${f%.tmpl}"; done
  chmod +x "$D"/.agents/skills/device-inventory/scripts/*.sh
  ```
  Tell user: start with one laptop via `device-inventory` (prompt in `devices/README.md`; never hand-fill snapshot data).
- Note: inner template skills stay `.tmpl` inside the plugin so plugin installers ignore them.
- Commit: `git -C "$D" add -A && git -C "$D" commit -m "chore: init $SLUG"`.

### 3.4 Private GitHub Repo (Optional)
Run ONLY if user asked for GitHub / Level 2 (`gh auth status` + confirmed `OWNER` required). Never propose public visibility:
```sh
gh repo create "${OWNER:+$OWNER/}$SLUG" --private --source "$D" --remote origin --push
```

### 3.5 Two-Way Link
- **HQ → Dept:** add 1 entry to HQ dept map (`AGENTS.md` or `projects.md`) matching existing table/list format, with path `../<slug>` and tasks path (`../<slug>/tasks/` or repo issues).
- **Dept → HQ:** verify `$D/AGENTS.md` names `../<HQ>` and where department tasks live.
Commit HQ map change alone.

### 3.6 Verify & Report
Verify symlinks/imports, `tasks/`, `.gitignore` (`git -C "$D" check-ignore -q zoom.mp4 && git -C "$D" check-ignore -q .env`), `CONTEXT.md` referenced in `AGENTS.md`, and both directional links (`../<HQ>` ↔ `../<slug>`). Report `✓/✗` table, added HQ map line, and what user fills next (purpose/canon/glossary — optionally via `grill-me`).

### 3.7 Adding a Skill to a Department
Place at `$D/.agents/skills/<kebab-name>/SKILL.md` with YAML frontmatter `name` (lowercase ASCII kebab-case matching folder) and `description` (what it does + trigger phrases). Ensure `.claude/skills -> ../.agents/skills` (or Windows junction per 3.3) exists; create it if missing. (Claude Code calls `/<name>`; Codex calls `$<name>` after restart.) Warn on collision with `~/.claude/skills` or `~/.agents/skills`. Never duplicate dept rules inside skill; reference `AGENTS.md`. Commit and verify discovery from dept folder.

## 4. Route Task
One task lives in one owner repo/department:
1. Read HQ routing map (`pattern → repo` or dept table).
2. Match keywords. Zero matches or ≥2 matching departments → ask user (never guess).
3. Search target repo/folder for duplicates; if found, update existing task.
4. Create task with verifiable done criterion and existing labels. Stop if task lacks clear outcome.

## 5. Build From Scratch
Walk step-by-step with human check after each:
1. **HQ:** default root `~/Projects` (or ask; ASCII path). Copy `templates/hq` from `https://github.com/serejaris/personal-corp-os.git` (or clone `https://github.com/serejaris/agent-starter.git` if user wants bundled `hq` skill), create `$HQ/stack/harness.md` (1 line: harness name), fill `me.md`.
2. **Rules:** map "where truth lives" to real user files.
3. **Tasks:** start Level 1 (`tasks/` files) unless user asks for Level 2 GitHub Issues.
4. **First department:** pick 1 painful repeatable domain only (Phase 3); never create 5 at once.
5. **Rhythm:** pick weekly retro/planning day (`daily`, `manager`, `retro` / `weekly-retro`, `weekly-planning`).
Never create empty placeholder files for future reports, decisions, or glossaries.

## Boundaries & Stop Rules
- Never fabricate workspace state; say "unknown" and name missing source.
- Never create a second source of truth, never write secrets/tokens into files, never make private data/repos public without explicit decision.
- Stop and ask before: deleting existing material, resolving conflicting duplicate truth, routing an unmapped domain, or creating any public repository.
