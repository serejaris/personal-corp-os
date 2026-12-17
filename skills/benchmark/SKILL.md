---
name: benchmark
description: >-
  Measure agent pipeline variants (ASR engine, transcript-to-notes LLM, critic/judge LLM)
  on your own data in an isolated container: wall time, cost per hour of input (USD and RUB
  with dated price sources), quality (WER/CER/term accuracy for ASR; code checks + separate
  judge model for LLM), producing results.json/csv and a static HTML report. Triggers:
  "benchmark", "бенчмарк", "сравни движки", "сколько стоит час записи",
  "какую модель взять для пайплайна", "compare ASR engines".
---

# Benchmark — Pipeline Measurement on Real Data

Compare engines/models on your own input instead of marketing claims. Pipeline slots (vary 1 slot per variant, hold rest fixed):
`recording → ASR engine → transcript → author LLM (notes/chapters) → code checks → judge LLM`
**Output language:** match user's language (natural Russian or English, never caveman prose).

## Scope
- Use for: ASR cost/accuracy comparison, swapping notes LLM (e.g. Claude → GLM), selecting highest-signal critic model before unattended runs.
- Not for: load testing, live latency SLOs, public leaderboard evals.

## Rules
1. **Isolated container:** run in dedicated LXC/VM (not laptop or prod); no inbound exposure, no SSH if host can exec; egress to APIs only (private net closed except explicit services like self-hosted ASR); lower CPU weight than prod.
2. **Keys from env only:** root-only `0600` `/etc/bench.env` (`EnvironmentFile=`), unprivileged runner, never print key values, redact provider error bodies.
3. **Uniform LLM harness:** run every LLM via `claude -p` against Anthropic-compatible endpoints (only model changes; tools/prompt/permissions fixed).
4. **Judge ≠ author:** `scripts/llm.py` rejects identical author/judge models.
5. **No answer leaks:** never feed the published answer of the same recording as a form reference; use a sibling example.
6. **Dated sourced prices:** every `prices.json` entry needs `source` + `checked` + day's central-bank FX; unsourced numbers stay out of reports.
7. **Keep `not_run` rows:** missing key, zero balance, or closed signup → keep row with reason + list price.
8. **Private inputs stay private:** recordings/transcripts live in a private repo; report HTML shows aggregates only.

## Steps
1. **Task file:** copy/edit `task.example.json` (audio, language, terms list, reference transcript, ASR/LLM variants + judges, `not_run` rows).
2. **Container setup:** install `ffmpeg`, Python venv (`httpx jiwer faster-whisper`), Node + `@anthropic-ai/claude-code`; pipe keys into `/etc/bench.env` (`0600`).
3. **ASR:** `python3 scripts/asr.py --task task.json --out runs/<name>` (sequential; reads ElevenLabs credits before/after).
4. **LLM:** implement pipeline adapter (see `examples/adapter_example.py` + `scripts/llm.py` contract), run `python3 scripts/llm.py --task task.json --out runs/<name> --stage author` on container, then `--stage judge` where judge key/subscription lives.
5. **Score:** `python3 scripts/score.py --task task.json --out runs/<name> --prices prices.json`.
6. **Report:** `python3 scripts/report.py --results runs/<name>/results.json --out report.html --notes notes.md`.
7. **Method note (`notes.md`):** record input, reference origin (note if made by engine X — read `term_accuracy` and pairwise WER alongside), number-word formatting effects (`"65"` vs `"шестьдесят пять"`), self-hosted host load/CPU threads, single-sample noise caveat (<2 WER pts), and `not_run` reasons.

## Engines & Metrics
- **ASR (`scripts/asr.py` `ENGINES`):** `elevenlabs` (Scribe + optional keyterms, `ELEVENLABS_API_KEY`), `openai_compat` (`/v1/audio/transcriptions` self-hosted/cloud), `faster_whisper` (CPU int8), `openrouter_audio` (`OPENROUTER_API_KEY`). Add custom adapters (Yandex SpeechKit, SaluteSpeech) to `ENGINES` returning `(text, raw_response, usage)`.
- **LLM:** `zai` (`ZAI_API_KEY` via `api.z.ai/api/anthropic`), `anthropic-local`, plus `openrouter`/`deepseek`/`anthropic-api`/`anthropic-oauth`.
- **ASR metrics** (lowercased, `ё→е`, stripped punctuation/speaker tags): `wer`, `cer`, `wer_termnorm`, `term_accuracy` (no ref needed), `term_recall`, `asr_pairwise_wer`, `rtf` (`wall/audio`).
- **LLM metrics:** pre/post-fix code checks, fix rounds, judge verdicts (critical/major/minor), tokens, turns, wall time.
- **Cost/hr modes:** `api_price`, `tokens`, `reported`, `server_share` (CPU-sec share of monthly server cost).

## Bundled Files
- `scripts/{asr,llm,claude_step,score,report,common}.py`, `task.example.json`, `prices.example.json`, `examples/adapter_example.py`.
