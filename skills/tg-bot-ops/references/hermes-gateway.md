# Hermes-Compatible Telegram Gateway

Reference for Telegram bots acting as gateways into an AI agent runtime. Replace all private values with placeholders:

| Private value | Public placeholder |
|---|---|
| bot username | `<BOT_USERNAME>` |
| host or SSH target | `<GATEWAY_HOST>` |
| service name | `<GATEWAY_SERVICE>` |
| home directory | `<GATEWAY_HOME>` |
| chat, topic, or user ID | `<CHAT_ID>`, `<TOPIC_ID>`, `<USER_ID>` |
| env file path | `<ENV_PATH>` |
| raw log lines, prompts, DMs | `<REDACTED_LOG_EXCERPT>` |

## Evidence Chain

Prove each layer independently for a silent gateway:

1. Telegram delivered the update to the Bot API token or MTProto session.
2. The gateway process received the update.
3. Mention or command filters allowed the message.
4. The agent runtime started a turn with expected context.
5. The runtime produced a reply or concrete error.
6. The gateway sent the reply to the right chat and thread ID.
7. The reply is visible in the target Telegram surface.

## Group And Topic Intake

- Prefer mention-gated mode in shared groups.
- Test command syntax separately from plain mentions.
- Preserve `message_thread_id` in non-General topics. Omit it for the General topic if `thread not found` occurs.
- After disabling BotFather privacy, remove and re-add the bot in the group before testing plain mentions.

## Safe Diagnostics

Check service status read-only:

```bash
ssh <GATEWAY_HOST> 'systemctl --user status <GATEWAY_SERVICE> --no-pager'
```

Never pull raw logs containing prompts, DMs, IDs, or hostnames into agent context. Filter or summarize on the host first and report with placeholders:

```text
gateway inbound: yes
agent turn: started
outbound send: chat=<CHAT_ID>, thread=<TOPIC_ID>
visible reply: yes, timestamp=<TIMESTAMP>
```

## Repair Checklist

1. Confirm bot username, target chat, topic, and sender.
2. Confirm gateway process owner and restart command.
3. Confirm env var names exist without printing values.
4. After explicit owner authorization for E2E sends, test command syntax first, then plain mention once privacy and group state are confirmed.
5. After explicit owner authorization, restart only the named gateway service.
6. Run a final authorized visible E2E check in the target surface.

## Public Reporting

```text
Status: verified in Telegram
Cause: privacy mode change required bot re-add before plain mentions reached the gateway
Evidence: raw update delivered, gateway inbound log, agent turn started, outbound reply visible in target topic
Boundary: host, token, chat id, and user data redacted
```
