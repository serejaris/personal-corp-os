---
name: benchmark
description: >-
  Use when choosing between engines or models for an agent pipeline and the
  answer must come from measurement on your own data (ASR, author model, or
  judge model). Triggers on "бенчмарк", "сравни движки", "сколько стоит час
  записи", "какую модель взять для пайплайна", "benchmark the pipeline".
---

# Benchmark

Measure ASR engines, author models, or judge models on your own recordings before choosing. One task file lists variants across fixed pipeline slots:

`input (recording) -> ASR engine -> transcript -> author model (notes, chapters) -> code checks -> judge model`

Scripts run variants sequentially and output wall time, cost per input hour with dated price sources, and quality against a reference. Not for load testing, live latency SLOs, or public dataset evals.

## Rules

1. **Isolation.** Run ASR and `--stage author` in a dedicated container (LXC/VM) away from laptops and production for clean timing and isolated keys. Exception: `--stage judge` may run on another machine with a subscription login (matching `llm.py --stage judge`), since judges only read existing files and do not affect author timing. Allow egress only to provider APIs and required private services such as self-hosted ASR.
2. **Env-only keys.** Pass secrets through a root-only env file in the container. Scripts read env variable names from the task, never print values, and redact error bodies.
3. **Uniform harness.** Run every LLM step via `claude -p` against Anthropic-compatible endpoints with identical tools, prompt, and permissions so only the model changes.
4. **Independent judge.** The judge never matches the author model (`llm.py` rejects identical pairs).
5. **No answer leaks.** Never show the author the published output for the same input. Provide a sibling example instead.
6. **Sourced prices.** Every `prices.json` entry needs `source`, `checked`, and same-day central-bank FX. Omit unsourced numbers from the report.
7. **Keep skipped rows.** Record variants not run (missing key, zero balance, closed signup) with reason and list price.
8. **Private inputs.** Store transcripts and recordings in a private repo. Publish only aggregate numbers on the report page.

## Steps

1. **Task file** (`task.example.json`): input audio, language, terms list, reference transcript, ASR variants, LLM variants with judges, and `not_run` rows.
2. **Container:** provision per Container below. Install `ffmpeg`, Python venv (`httpx jiwer faster-whisper`), Node, and `@anthropic-ai/claude-code`. Pipe keys from your secret store into `/etc/bench.env` (root 600).
3. **ASR:** `python3 scripts/asr.py --task task.json --out runs/<name>` (sequential runs, ElevenLabs credits sampled before and after).
4. **LLM:** write an adapter matching `scripts/llm.py`, then run `--stage author` in the container and `--stage judge` where the judge key or subscription login lives:
   `python3 scripts/llm.py --task task.json --out runs/<name> --stage author|judge`
5. **Score:** `python3 scripts/score.py --task task.json --out runs/<name> --prices prices.json`
6. **Report:** `python3 scripts/report.py --results runs/<name>/results.json --out report.html --notes notes.md`
7. **Method note:** document input, reference origin, skipped rows, and known biases next to results.

## Engines and Providers

| Slot | Engine id | Tested | Needs |
|---|---|---|---|
| ASR | `elevenlabs` (Scribe, optional keyterms) | yes | `ELEVENLABS_API_KEY` |
| ASR | `openai_compat` (`/v1/audio/transcriptions`: GigaAM, speaches, cloud) | yes | server URL, optional key |
| ASR | `faster_whisper` (CPU, int8) | yes | one-time model download |
| ASR | `openrouter_audio` (chunked `input_audio` chat) | request path only | `OPENROUTER_API_KEY` with balance |
| LLM | `zai` (GLM via `api.z.ai/api/anthropic`) | yes | `ZAI_API_KEY` |
| LLM | `anthropic-local` (local login) | yes | Claude Code logged in |
| LLM | `openrouter`, `deepseek`, `anthropic-api`, `anthropic-oauth` | not yet | key with balance |

Add Yandex SpeechKit or SaluteSpeech under `ENGINES` in `asr.py` (input: audio path, output: text, raw response, usage).

## Metrics

ASR (normalized by lowercasing, `ё -> е`, and stripping punctuation and speaker tags):

- `wer`, `cer`: word and character error rates vs reference
- `wer_termnorm`: WER after normalizing known term distortions in both texts
- `term_accuracy`: canonical term share `canon / (canon + known distortions)`, no reference required
- `term_recall`: canonical term mentions vs reference
- `asr_pairwise_wer`: pairwise WER across engines, reference-free
- `rtf`: wall time / audio duration

LLM: pre/post-fix code checks, fix rounds, judge verdicts (critical/major/minor counts), tokens, turns, wall time.

Cost per input hour: list price (`api_price`), `tokens * list price` (`tokens`), provider-reported (`reported`), or monthly CPU-second share (`server_share`) for self-hosted engines.

## Bias Checklist (Method Note)

- State reference origin (a reference generated by engine X favors X in WER, so read `term_accuracy` and pairwise WER alongside it).
- Note number formatting ("65" vs "шестьдесят пять" both score as WER errors).
- Record host CPU threads and neighbors for self-hosted runs.
- Treat differences under 2 WER points on a single recording as noise.

## Container Minimums

This skill does not create infrastructure. Require no inbound exposure (no SSH when host exec works), services started via `EnvironmentFile=` as an unprivileged user, and lower CPU weight (`cpuunits`) than production neighbors.

## Files

- `prices.example.json`: sourced price table checked 2026-09-30
- `examples/adapter_example.py`: minimal adapter (`author -> checks -> one fix -> judge`), tested with GLM-5.3-Flash as author and GLM-5.3 as judge
