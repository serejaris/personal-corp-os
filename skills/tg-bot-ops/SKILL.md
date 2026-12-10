---
name: tg-bot-ops
description: >-
  Operate, debug, deploy, or monitor a Telegram bot or Telegram-to-agent
  gateway. Triggers on bot not responding, webhook checks, restart, deploy,
  Bot API errors, or "бот не отвечает".
---

# Telegram Bot Ops

Verify whether a Telegram bot receives updates, processes them in the intended runtime, and delivers visible replies to the right chat, user, or forum topic.

## Public Safety

- Default to read-only diagnostics.
- Never print tokens, `.env` values, connection strings, raw logs, private DMs, payment payloads, session files, or full user records.
- Use placeholders in notes and reports: `<TELEGRAM_BOT_TOKEN>`, `<TELEGRAM_USER_ID>`, `<CHAT_ID>`, `<TOPIC_ID>`, `<WEBHOOK_URL>`.
- Never send Telegram messages, call `getUpdates`, restart production services, change webhooks, edit BotFather settings, or deploy without explicit owner authorization for that exact action.
- If a real secret appears in repo files, logs, or prompts, stop diagnostics immediately and alert the owner to rotate it.

## Context To Collect

Identify if missing:
- bot repo, runtime, and deployment target (local, Docker, systemd, Railway, Render, Fly, Vercel)
- update mode: HTTP Bot API webhook, HTTP Bot API polling, MTProto bot session, or MTProto user session
- env source for `TELEGRAM_BOT_TOKEN`
- expected symptom, target chat or topic, and timestamp
- whether mutating actions (E2E send, restart, deploy) are authorized

## Diagnostic Flow

1. **Repo and runtime**: inspect entrypoints, process manager, deploy config, and git state.
2. **Environment**: verify required env var names exist without printing values.
3. **Update mode**: classify into one of the four modes above. Pick one mode per token or account unless deduplication is explicit.
4. **Bot API identity**: for Bot API runtimes, run `getMe` via a masked token helper.
5. **Webhook and logs**: run `getWebhookInfo` and inspect runtime logs without exposing raw private data.
6. **Single update owner**: resolve `409 Conflict` from the error message. Webhook conflict requires aligning webhook vs `deleteWebhook`. Competing `getUpdates` requires locating the duplicate polling owner.
7. **Telegram delivery (optional, owner authorization required)**: skip in default read-only diagnostics. Only after explicit owner authorization, send a fresh nonce via Bot API or Telethon user session to test visible delivery.
8. **Handler and runtime**: verify from existing logs (or the authorized nonce trace) that the runtime received and processed the update.
9. **Outbound response**: verify from logs (or the authorized E2E reply) that the bot sent to the expected chat or topic.
10. **Incident report**: return the Output Format below.

## Telegram-To-Agent Gateways

When the bot bridges Telegram into an AI agent runtime, read [references/hermes-gateway.md](references/hermes-gateway.md). Keep all handles, hosts, services, paths, chat IDs, topic IDs, and logs redacted or replaced with placeholders.

## Bot API vs Telethon

- **Bot API**: HTTP interface for bot tokens (`getMe`, `getWebhookInfo`, `getUpdates`, webhooks, `sendMessage`, callbacks, payments).
- **Telethon (MTProto)**: bot runtime via `start(bot_token=...)` or user-session E2E harness showing what a real user sees.

## Webhook And Polling Checks

Avoid placing token-bearing URLs in shell history, process listings, or logs. Use an inline helper:

```python
import json, os, urllib.request

token = os.environ["TELEGRAM_BOT_TOKEN"]
for method in ("getMe", "getWebhookInfo"):
    with urllib.request.urlopen(f"https://api.telegram.org/bot{token}/{method}") as response:
        data = json.load(response)
    print(method, {"ok": data.get("ok"), "result_keys": sorted((data.get("result") or {}).keys())})
```

Report webhook state as:

```text
getWebhookInfo: webhook_url=<set|empty>, pending_update_count=<n>, last_error=<redacted>
```

Direct `getUpdates` consumes pending updates and mutates offset state. Run it only with owner authorization, a fresh nonce, short timeout, known update owner, and restore plan.

## Forum Topics And Privacy

- Non-General forum topics require preserving `message_thread_id`.
- General topic omits `message_thread_id`.
- With privacy mode on, non-admin bots see commands, replies to the bot, inline via-bot messages, service messages, private chats, and channels they belong to. Admin bots receive all group messages.
- Changing privacy settings or removing and re-adding a bot affects group visibility and requires owner authorization.

## Restart And Deploy Gate

Before any authorized restart or deploy:
- identify the update owner and process
- record current status and rollback command
- state expected downtime and risk
- run post-change `getMe`, webhook or polling check, and an authorized visible smoke test

## Output Format

1. **Status**: `not checked`, `local only`, `runtime checked`, `verified in Telegram`, or `blocked`.
2. **Evidence**: commands and checks run, secrets redacted.
3. **Finding**: failing layer or confirmed healthy layer.
4. **Action**: what changed or the next safe step.
5. **Public safety**: confirm no secret, user data, or private payload was exposed. If a real secret was found, diagnostics must have stopped immediately with status `blocked` and an alert to the owner to rotate it.
