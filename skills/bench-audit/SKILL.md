---
name: bench-audit
description: "Audit projects, tasks, and available model harnesses/accounts (without reading secrets), find or offer to create a private hq, save capabilities with evidence statuses, propose benchmark task types, and log runs with immutable run_id and model passport. Triggers: bench audit, what to benchmark, check model accounts, /bench-audit, аудит бенчей, что забенчить."
---

# Benchmark & Capability Audit (`bench-audit`)

Portable audit skill for any workspace on Windows, macOS, or Linux. Finds an existing `hq` (via `hq.json` or parent folders), or offers to create a private `hq` from the starter manifest before running benchmarks.

## Steps

### 0. Locate `hq` and `bench`

1. Run the read-only environment scanner (never reads or prints keys/tokens):
   ```bash
   python3 scripts/discover_env.py --json
   ```
   (Run from this skill folder or pass `--cwd <target_dir>`.)
2. **If `hq` is missing:** stop and ask the user with two explicit options and their consequences:
   - *(Recommended)* Create a private `hq` from `templates/hq.manifest.json` (includes `hq.json`, `AGENTS.md`, `.gitignore`, `tasks.md`, and lightweight `bench/`) so capabilities, models, and `run_id` history stay in one private repo.
   - Run a one-off audit in the current folder without creating `hq` (faster now, run history stays local and unindexed).
3. **If `hq` and `bench` exist:** read `<bench>/README.md` (or `<bench>/AGENTS.md` if present) and `<hq>/AGENTS.md` before pinging or running models.

### 1. Discover harnesses, accounts, and connections (with evidence)

1. Combine `discover_env.py --json` output (`claude`, `codex`, `agy`, `qodercli`, `opencode`, `gh`, T3 providers if present) with any live orchestrator capabilities in your current client.
2. Mark every detected capability honestly by evidence status:
   - `observed`: binary/version or live ping succeeded on this host.
   - `declared`: listed in config/registry, not live-checked in this session.
   - `unavailable`: binary missing, logged out, or returned auth/quota error.
   Never read key files, Keychain, or `.env` values; label accounts only by safe aliases (profile dir name or `A1`/`A2`).
3. Save or refresh `<hq>/stack/capabilities.md` with:
   ```bash
   python3 scripts/discover_env.py --save <hq>/stack/capabilities.md
   ```
   Update `<bench>/models.yml` with working model IDs and channels.

### 2. Audit active projects and tasks (product meaning + anti-bloat)

1. Review active repositories from `discover_env.py`, recent commits/PRs (last 7–14 days), open issues, and any high-burn tasks or multi-round review loops.
2. For each candidate task, write down:
   - **Product meaning** in 1–2 plain sentences.
   - **Scope check:** can the spec be compressed 3–5x without losing the product outcome? Tag each benchmark as `stress` (full complex spec to separate top models) or `lean` (minimal working slice to measure everyday speed and cost).

### 3. Propose 3–5 benchmark task types

Present 3–5 concrete candidates drawn from the user's real projects across task types:

| Type | Source from projects | Objective check |
|---|---|---|
| `code-e2e` | Frozen commit before a real PR or bugfix | Hidden automated tests against real DB/CLI/API |
| `stress-vs-lean` | Same product goal in full vs compressed spec | Compare pass rate, wall time, and cost before/after |
| `audit-blind` | Frozen repo/logs/content slice | Two blind critics from different model families on A/B/C |
| `content-eval` | Real draft doc, post, or prompt | Style/fact linter plus blind review |
| `ui-visual` | Page, component, or layout fix | Desktop and mobile screenshots with visual rubric |

For each candidate list source SHA/issue, `stress` or `lean` mode, verification method, and candidate models from Step 1. Ask the user which one to run (mark one recommended).

### 4. Run isolated arms and log immutable `run_id`

1. For coding or repo tasks, isolate every arm via `git archive <base_sha>` into a fresh temp directory plus `git init` (zero future commits, zero access to solution branches).
2. Run arms in parallel and score with the same evaluator.
3. Log every arm into `<bench>/runs/index.jsonl` with an immutable `run_id` (`YYYY-MM-DD-<suite>-<arm>-01`, incrementing suffix on retries) and full model passport (`id`, `channel`, `vendor`, `harness`, `harness_version`, `effort`, `host`, `result`, `usage`, `artifacts_path`):
   ```bash
   python3 scripts/log_run.py --index <bench>/runs/index.jsonl --models <bench>/models.yml --record <run.json>
   python3 scripts/log_run.py --index <bench>/runs/index.jsonl --models <bench>/models.yml --validate
   ```
4. Check graduation limits in `<hq>/AGENTS.md`: move `bench/` to a sibling private repo `../bench` if binary fixtures exceed 5–10 MB, tracker noise grows, access rules diverge, or the suite adds its own build stack.
