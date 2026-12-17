---
name: it-ram-doctor
description: "Find and kill memory-hogging process tails (idle Claude Code sessions, closed-app leftovers, orphans, stale dev servers, zombies) on macOS or Linux; read-only snapshot first, kill only on owner's word. Triggers: 'slow', 'swap', 'low memory', 'kill the tails', 'clean up memory', 'ram doctor', 'тормозит', 'своп', 'почисти память'."
---

# IT RAM Doctor

Snapshot is read-only; Step 4 kills ONLY after owner's word.
**Output language:** match user's language (natural Russian or English, never caveman prose).

## Real Memory-Shortage Signs
Raw "13/16 GB used" or static swap size is NOT load (macOS caches/compresses RAM; swap only drops on reboot). Memory is genuinely short if ANY holds:
- `sysctl kern.memorystatus_vm_pressure_level` is `4` or sustained `2` ([Apple Silicon threshold](https://github.com/anthropics/claude-code/issues/73834)); `memory_pressure | tail -1` shows `<25–30%` free;
- `Swapouts` in `vm_stat` increases between readings 1 min apart;
- swap grows 3 readings in a row.
No signs → clean only on direct request. Measure processes with `top -o mem` or `footprint` (`ps` understates compressed RAM).

## Procedure (Steps 1–5)
1. **Snapshot (read-only).** From skill root:
   ```bash
   bash scripts/tails-macos.sh                                                         # local macOS
   ssh -o BatchMode=yes -o ConnectTimeout=8 <alias> 'bash -s' < scripts/tails-<os>.sh  # remote
   ```
   Save summary as "before" and capture top of `top -o mem` (script omits launchd/systemd services, system procs, `Claude.app`, and active session children — one live heavy job can dwarf all tails).
2. **Decide.** Map each script row (script outputs Russian class labels):
   - `claude-сессия` (Claude Code CLI) → check id via `list_sessions`; tail = `lastActivityAt` >12h AND not `isRunning` AND idle → `kill`; `"не найдена"` or remote host → `ask`.
   - `хвост закрытого приложения` (`X.app` PPID 1 while `X` closed + children) → `kill`.
   - `сирота` (PPID 1 workers: omp/bun, Chrome for Testing, npx/MCP, grok/codex) → `kill`.
   - `dev-сервер` (orphan `http.server`/vite/`npm run dev` >1d) → `ask`.
   - `зомби` (`STAT Z` >1m) → name parent to reap.
3. **Show.** Present table (`row | action | what dies with it`, naming dev servers & ports attached to any Claude process). Explicit `"kill"`/`"clean up"` → Step 4; `"slow"`/`"swap"` → wait for owner's word.
4. **Kill (bash array, TERM → KILL):**
   ```bash
   bash -c 'pids=(111 222 333); kill -TERM "${pids[@]}"; sleep 4
     for p in "${pids[@]}"; do kill -0 "$p" 2>/dev/null && kill -KILL "$p"; done'
   ```
   - Wrap in `bash -c` (zsh `kill $pids` with a string silently kills nothing).
   - Idle Claude sessions ignore `SIGTERM` — `KILL` pass is mandatory.
   - Check freed dev-server ports via `lsof -iTCP:<port> -sTCP:LISTEN` (background `&` servers outlive parent).
5. **Verify.** Re-run snapshot script; report pressure + candidate RSS before vs after (do not use swap size as success metric). Killed Claude sessions stay in app list and resume on next message. Freeing Desktop renderer/main RAM requires explicit app restart after verifying no live work is interrupted.

## Off Limits
- Current session; active or `isRunning` Claude sessions; launchd/systemd services; `Claude.app`.
