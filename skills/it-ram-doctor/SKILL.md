---
name: it-ram-doctor
description: >-
  Find idle process tails holding memory and kill them on owner approval. Use
  on "slow", "swap", "kill the tails", or after closing heavy apps.
---

# it-ram-doctor

## When memory is short

"13 of 16 GB used" and swap size alone do not indicate pressure: macOS caches aggressively and swap stays allocated until reboot. Memory is short when any of these holds:
- `sysctl kern.memorystatus_vm_pressure_level` is 4, or stays at 2 persistently (on Apple silicon 2 occurs under normal compression, [threshold](https://github.com/anthropics/claude-code/issues/73834)), or `memory_pressure | tail -1` shows under 25-30% free
- `Swapouts` in `vm_stat` rise between two readings 1 minute apart, or swap grows across three consecutive readings

Without these signs, clean only on direct request. Measure process memory with `top -o mem` or `footprint` (`ps` understates compressed memory).

## Procedure

1. **Snapshot.** From the skill root:

   ```bash
   bash scripts/tails-macos.sh                                                        # local
   ssh -o BatchMode=yes -o ConnectTimeout=8 <alias> 'bash -s' < scripts/tails-<os>.sh # remote
   ```

   Keep the summary as "before" and capture top entries from `top -o mem` (the script omits off-limits and system processes, and one live job can outweigh all tails). Done when you hold the table, summary, and top of `top`.

2. **Decide.** Match each row class (script prints these Russian labels and a `причина и что умрёт вместе` column):

   | Class | Meaning | Action |
   |---|---|---|
   | `claude-сессия` | Claude Code CLI (bundled or standalone) | kill if tail |
   | `хвост закрытого приложения` | `X.app` process with PPID 1 while `X` is closed, plus descendants | kill |
   | `сирота` | PPID 1 worker (omp/bun, Chrome for Testing, npx/MCP, grok/codex) | kill |
   | `dev-сервер` | Parentless `http.server`, vite, `npm run dev` older than 1 day | ask |
   | `зомби` | STAT `Z` older than 1 minute | name parent to reap |

   Check `claude-сессия` via `list_sessions`: a session is a tail when `lastActivityAt` is older than 12 h, `isRunning` is false, and no work is active. Mark `не найдена` IDs and remote sessions as `ask`. Done when every row has an action and every claude row is `tail`, `live`, or `ask`.

3. **Show.** Present the table to the owner (row, action, what dies with it). For claude sessions, list dev servers and ports from `причина и что умрёт вместе`. Requests like "kill" or "clean up" proceed to step 4. Requests like "slow" or "swap" wait for owner approval. Done when the owner has seen the table and approval is granted or not needed.

4. **Kill.** Terminate only `kill` rows and owner-approved `ask` rows in bash with an array (SIGTERM then SIGKILL):

   ```bash
   # bash -c avoids zsh string splitting on `kill $pids`
   bash -c 'pids=(111 222 333); kill -TERM "${pids[@]}"; sleep 4
     for p in "${pids[@]}"; do kill -0 "$p" 2>/dev/null && kill -KILL "$p"; done'
   ```

   Idle claude sessions ignore SIGTERM, so the SIGKILL pass is required. Check orphaned dev-server ports with `lsof -iTCP:<port> -sTCP:LISTEN`. Done when no targeted PID answers `kill -0` and killed dev-server ports are free.

5. **Verify.** Rerun the snapshot script and report memory pressure and tail RSS before and after (swap is not the metric). A killed claude session stays in Claude.app's list and resumes on the next message. Killing it does not free Claude.app renderer and main process memory: freeing that requires restarting Claude.app, allowed only after explicit owner approval and checking no active work is interrupted, followed by another snapshot. Done when killed tails are gone and before/after readings are reported.

## Off limits

- current session, active or `isRunning` claude sessions, and their descendants
- launchd services (on Linux, `.service` units)
- `Claude.app`: off-limits to `kill`. Restart is allowed only after explicit owner approval in step 5.
