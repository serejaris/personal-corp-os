---
name: audit-agent-rules
description: "Audit AGENTS.md files (root and nested) and startup skill descriptions in a folder: measure line/byte budgets (Codex 32 KiB / 8,000-char catalog, Claude Code 1,536-char cap), classify lines, report top fixes, edit only after user says yes. Triggers: 'audit rules', 'аудит правил', 'проверь AGENTS.md', 'почему агент не слушается правил', 'проверь скиллы'."
---

# Audit Agent Rules

Inspect agent rule files and startup skill catalog in the current folder; output an action table; edit files ONLY after explicit `"yes"` / row selection.
**Output language:** match user's language in plain, non-jargon prose (never caveman prose; explain any technical term once via its effect on agent behavior).

## Scope
- `AGENTS.md` in current folder and all subfolders (shared by T3 Code, Claude Code, Codex, Antigravity, OpenCode, Qoder, others).
- `CLAUDE.md`, `CLAUDE.local.md`, `.claude/rules/`: report as 1 finding if they hold separate text (causes harness rule split); do not audit line-by-line.
- Skills in `.agents/skills`, `.claude/skills` (up to git root), `~/.agents/skills`, `~/.codex/skills`, `~/.claude/skills`.

## Four Criteria
1. **Every rule line is a Route, Boundary, or Constant Behavior.**
   - Route: points to file/skill (`"Write posts via skill post"`).
   - Boundary: hard allow/forbid (`"archive/ is read-only"`).
   - Constant behavior: applies to every prompt (`"Reply concisely in Russian"`).
   - Anything else leaves the file (procedures → skill/`docs/`, history → git, reference → `docs/`, subfolder rule → nested `AGENTS.md`). Test: if deleted, would agent err? No → cut.
2. **≤200 lines & Codex 32 KiB chain budget.** Codex concatenates every `AGENTS.md` from repo root to working dir into 32,768 UTF-8 bytes (Cyrillic = 2 bytes/char); overflow is silently truncated.
3. **Root `AGENTS.md` is a navigator.** Details live in linked files/skills; every nested `AGENTS.md` needs a route line from root so sessions started at root see it.
4. **Skill `description` answers "what it does + when to trigger".** Short, non-overlapping. Codex budgets 2% of context window (8,000 chars fallback) for startup descriptions before truncating; Claude Code clips any single description at 1,536 chars.

## Procedure (Keep Steps 1–9 Intact)
1. **Measure.** Run read-only scanner: `python3 <skill-dir>/scripts/scan.py .` (if no Python, compute manually). Read full output; treat every hit as a candidate to verify by reading.
2. **Separate active rules from samples.** Audit working subfolder rule files line-by-line. Mark templates/handouts/archives in 1 line (`"sample, not audited line-by-line"`, noting if auto-load interferes).
3. **Classify lines.** Read root and every active nested `AGENTS.md` fully. Tag each line with Criterion 1 class or `"move/cut"` + target per [references/where-lines-go.md](references/where-lines-go.md). Flag duplicates, contradictions (list both options for user to choose), and broken routes.
4. **Check routes & Codex chains.** Confirm every nested `AGENTS.md` has a task-named route in root (check folder-only mentions by eye). Report any Codex chain `>32,768` bytes with exact truncation point.
5. **Check skill catalog.** Compare total description chars against 8,000; verify each has "what + when"; inspect scanner's similar-description pairs for task overlap; flag duplicate skill copies and broken symlinks. Note in 1 line that plugin/built-in skills are outside scanner scope.
6. **Report.** Lead with invisible rules (Codex truncation, missing routes, split `CLAUDE.md`/`AGENTS.md`), then off-type lines, then skills. Top ≤15 highest-impact rows in table (`# | Where (file:line) | Issue | Criterion | Concrete fix`), rest briefly under "More". Mark home-folder skills as shared across all repos. Every row must carry a concrete fix or option question.
   ```markdown
   **Summary.** Rule files: N, lines: N, bytes: N. Longest Codex chain: N / 32,768 bytes. Catalog skills: N, descriptions: N chars (Codex guide: 8,000).

   | # | Where | Issue | Criterion | Fix |
   |---|---|---|---|---|
   ```
7. **Ask `"Rewrite?"` / `"Переписать?"`.** Stop; do zero edits until user answers yes or picks row numbers.
8. **Rewrite.** Before editing: verify clean git working tree (or user consents to edit on dirty tree); without git, back up to `rules-backup-YYYY-MM-DD/`. Follow [references/where-lines-go.md](references/where-lines-go.md): write moved content in destination BEFORE deleting from source. Edit `~/...` skills ONLY if user explicitly selected them. Never edit installed plugin skills (offer disabling plugin instead).
9. **Re-measure & smoke test.** Re-run `scan.py .` and show `before → after` numbers. Ask user to open a fresh session in that folder (or subfolder for nested file) and test rule recall (`"Without opening files, state the AGENTS.md rule on <topic>"`) and skill trigger phrase. If missed, diagnose and fix.

## Boundaries
- Strictly read-only until Step 7 approval.
- Never invent new rules unasked; propose obvious missing rules as separate report rows.
- Mention global harness files (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`) if oversized or conflicting; edit only on direct request.
- Hard bans that cannot rely on prompt compliance (no push, no delete) → recommend harness settings/hooks, keep rule line as explanation.

## Sources
- Anthropic memory, best practices, skills, and Agent Skills: https://code.claude.com/docs/en/memory · https://code.claude.com/docs/en/best-practices · https://code.claude.com/docs/en/skills · https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- OpenAI Codex AGENTS.md & skills: https://learn.chatgpt.com/docs/agent-configuration/agents-md · https://learn.chatgpt.com/docs/build-skills
