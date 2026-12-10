---
name: claude-sessions-sync
description: Sync Claude Code session records between two Anthropic accounts in the Claude desktop app on macOS. Use when switching accounts (for example when one hits usage limits) and old sessions disappear from the picker, or to mirror records before/after a switch.
---

# Claude Sessions Sync

Verified 2026-10-01 to 2026-10-07 on Claude Code 2.1.286 (macOS).

## Storage

- Session records: `~/Library/Application Support/Claude/claude-code-sessions/<accountUuid>/<orgUuid>/local_*.json`. The picker lists only the active account and org pair, hiding other accounts.
- Transcripts: `~/.claude/projects/` (shared across accounts, linked by `cliSessionId`, leave untouched).
- Ignore empty race folders (`<old-account>/<new-org>`) created during account switches.

## Procedure

1. Close Claude desktop fully: verify `pgrep -f "/Applications/Claude.app/Contents/MacOS"` returns nothing, or run `osascript -e 'quit app "Claude"'` and wait (a running app rolls back copies from `LSS-cached-sessions`).
2. Pick both active org folders: under each `<accountUuid>`, select the `<orgUuid>` subfolder containing the freshest `local_*.json` record by `mtime`.
3. Set `FIRST` and `SECOND` in the script below and run it for bidirectional newest-wins sync of `local_*.json`, `archived-sessions.idx`, and `deleted_*` markers (one-way copies drift and resurrect deleted sessions). Leave transcripts, `scheduled-tasks.json`, and `backlog/` untouched.
4. Reopen Claude, switch to the target account, and verify the picker count.

## Sync Script

```python
import os, json, shutil

SESS = os.path.expanduser("~/Library/Application Support/Claude/claude-code-sessions")
FIRST  = f"{SESS}/<account-uuid-1>/<org-uuid-1>"
SECOND = f"{SESS}/<account-uuid-2>/<org-uuid-2>"

def records(d):
    return {f: os.path.getmtime(os.path.join(d, f))
            for f in os.listdir(d) if f.startswith("local_") and f.endswith(".json")}

f_rec, s_rec = records(FIRST), records(SECOND)
for f, m in s_rec.items():
    if f not in f_rec or m > f_rec[f]:
        shutil.copy2(os.path.join(SECOND, f), os.path.join(FIRST, f))
for f, m in f_rec.items():
    if f not in s_rec or m > s_rec[f]:
        shutil.copy2(os.path.join(FIRST, f), os.path.join(SECOND, f))

arch = set()
for d in (FIRST, SECOND):
    p = os.path.join(d, "archived-sessions.idx")
    if os.path.exists(p):
        try: arch |= set(json.load(open(p)).get("archived", []))
        except Exception: pass
idx = {"v": 1, "archived": sorted(arch)}
for d in (FIRST, SECOND):
    json.dump(idx, open(os.path.join(d, "archived-sessions.idx"), "w"))

for a, b in ((FIRST, SECOND), (SECOND, FIRST)):
    for f in os.listdir(a):
        if f.startswith("deleted_") and not os.path.exists(os.path.join(b, f)):
            shutil.copy2(os.path.join(a, f), os.path.join(b, f))
```

## Gotchas

- Claude Code prunes old transcripts after roughly a month, so older synced records open empty.
- Rerun after every account switch.
- Continuing a moved session sends its transcript to the active account (relevant between personal and work orgs).
- No official cross-account migration exists (`anthropics/claude-code#48511` closed as not planned). Terminal `claude --resume <id>` sees all local sessions across accounts.

Write-up (Russian): [Два аккаунта Claude Code: как работать и переключаться](https://sereja.tech/blog/claude-code-sessions-between-accounts/)
