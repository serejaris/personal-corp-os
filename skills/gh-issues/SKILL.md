---
name: gh-issues
description: >-
  Manage GitHub issues via gh CLI: issue-to-PR flow, labels, milestones, and AI
  context handoff comments. Use when creating, triaging, tracking, pausing, or
  resuming GitHub issues.
---

# GitHub Issues CLI

Manage GitHub issues via `gh` CLI with a single compact AI context comment per issue.

## Labels

| Label | Meaning |
|---|---|
| `backlog` | Queued |
| `in-progress` | Active work |
| `blocked` | Blocked |
| `review` | Needs review |

## Issue Lifecycle

### Create Issue

```bash
gh issue create -t "Simplify bot flow" -b "## Problem
Bot stopped converting. Current flow is complex.

## Steps
- [ ] Analyze current flow
- [ ] Implement change"
```

### View Active Issues

```bash
gh issue list -l in-progress -s open
gh issue list --assignee @me -s open
gh issue list -s open --json number,title,labels --jq '
  .[] | select(.labels[].name == "in-progress") | "#\(.number): \(.title)"
'
```

### Start Working (Canonical Flow)

1. Mark the issue `in-progress`:

```bash
gh issue edit 45 --add-label in-progress --remove-label backlog
```

2. Read the issue body and load any saved AI context (see [Read, Save, and Update](#read-save-and-update)):

```bash
gh issue view 45 --json number,title,body
```

3. Optional: create and check out a linked branch:

```bash
gh issue develop 45 --checkout
```

### Pause or Block

Save AI context first (see AI Context below). If blocked, switch labels and note the blocker:

```bash
gh issue edit 45 --add-label blocked --remove-label in-progress
gh issue comment 45 --body "Blocked: waiting for API access"
```

### Ship PR and Complete

```bash
git add . && git commit -m "fix: #45"
gh pr create --fill
gh issue close 45 -c "Fixed in PR #456"
```

Adding `Fixes #45` in the PR body closes the issue on merge.

### Milestones

```bash
gh api repos/:owner/:repo/milestones --jq '.[].title'
gh issue edit 45 -m "v2.0"
```

## AI Context

Use one single short schema (`Files`, `Done`, `Next`, `Resume`) inside an `AI-CONTEXT` comment. Details and example live in [references/context-template.md](references/context-template.md).

```markdown
<!-- AI-CONTEXT:START -->
## Context | IN_PROGRESS
**Files:** `file.py:45`, `other.py:120`
**Done:** step1, step2
**Next:** next step
**Resume:** One-line summary for cold start
<!-- AI-CONTEXT:END -->
```

### Read, Save, and Update

```bash
# Read saved context
gh issue view 45 --json comments --jq '
  .comments[] | select(.body | contains("AI-CONTEXT:START")) | .body
'

# Get numeric comment ID for REST PATCH (update instead of creating duplicates)
gh api repos/:owner/:repo/issues/45/comments --jq '
  .[] | select(.body | contains("AI-CONTEXT:START")) | .id
'

# Create first context comment
gh issue comment 45 --body-file .ai-context.md

# Update existing context comment
gh api repos/:owner/:repo/issues/comments/COMMENT_ID \
  --method PATCH -f body="$(cat .ai-context.md)"
```

## Common Mistakes

| Mistake | Fix |
|---|---|
| Missing `--json` | Pass `--json field1,field2` |
| Shell loop for batch edits | Pass multiple IDs: `gh issue edit 1 2 3` |
| Parsing output with `grep` | Use `--jq` |
| Missing closed issues | Add `-s all` (default is open only) |
| `{owner}/{repo}` in `gh api` | Use `:owner/:repo` |
| Duplicate AI context comments | Patch the existing comment ID |
