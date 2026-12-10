---
name: meeting-copilot
description: Use when preparing for, running, or closing a live meeting with an AI assistant dashboard. Triggers on "meeting copilot", "live copilot", "prepare for a call", "update copilot", "close the session", or requests to turn transcript deltas into meeting questions, topic maps, decisions, and follow-ups.
---

# Meeting Copilot

Create and update a local HTML dashboard in a private workspace for a live meeting. It shows context, live questions, topic progress, decisions, risks, and follow-ups on a second screen.

## Modes

| Mode | When | Output |
|---|---|---|
| CREATE | Before the meeting | Local dashboard app with context and prepared questions |
| UPDATE | During the meeting | Live tabs updated from transcript deltas |
| CLOSE | After the meeting | Summary, action items, system-of-record updates, optional sanitized export |

## CREATE

Inputs: meeting title or contact, meeting type (discovery, sales, mentoring, support, hiring, partnership), date, context files (if any), and output directory.

Create this layout:

```text
YYYY-MM-DD-meeting-copilot/
  app/
    index.html
    app.js
    components.js
    styles.css
    tabs/
      briefing.js
      questions.js
      topics.js
      decisions.js
      followups.js
  state/
    transcript.txt
    diff.py
```

Write `state/diff.py` from the script in UPDATE below.

Dashboard tabs:

- `briefing.js`: goal, known context, participants, constraints
- `questions.js`: grouped live questions
- `topics.js`: topic map (`planned`, `discussed`, `blocked`, `decided`)
- `decisions.js`: decisions, risks, blockers, open loops
- `followups.js`: action items, owners, due dates, follow-up draft

If using ES modules, serve over HTTP and open `http://127.0.0.1:8080`:

```bash
cd YYYY-MM-DD-meeting-copilot/app
python3 -m http.server 8080
```

## UPDATE

Incoming input is usually a full transcript. Treat it as sensitive and process only the suffix delta via `state/diff.py`:

```python
#!/usr/bin/env python3
import pathlib
import sys

baseline = pathlib.Path(__file__).parent / "transcript.txt"
old = baseline.read_text() if baseline.exists() else ""
new = sys.stdin.read()
old_s = old.strip()
new_s = new.strip()

if not old_s:
    sys.stdout.write(new)
elif new_s.startswith(old_s):
    sys.stdout.write(new_s[len(old_s):].lstrip())
else:
    sys.stderr.write("[diff] baseline mismatch; using full transcript\n")
    sys.stdout.write(new)
```

Update loop:

1. Save incoming transcript to `state/transcript-new.txt`.
2. Run `python3 state/diff.py < state/transcript-new.txt > state/delta.txt`.
3. Read `state/delta.txt`.
4. Update only live tabs (`questions.js`, `topics.js`, `decisions.js`, `followups.js`) to keep refresh latency low. Update long-term profile or history files only when requested.
5. Move `state/transcript-new.txt` to `state/transcript.txt`.
6. Report what changed and prompt the user to refresh.

## Question Design

Organize 3-6 topic groups with 3-6 questions per group (for example check-in and goal, business context, budget/timeline/constraints, decision criteria, risks and blockers, next steps). Highlight critical questions on money, deadlines, authority, legal limits, and irreversible choices.

```js
function questionGroup(title, items) {
  if (!items.length) return "";
  return card(title, `<ul>${items.map((item) => `<li>${item}</li>`).join("")}</ul>`);
}
```

## Topic Map

Track every topic in one of four states matching the visual markers:

- filled marker: `discussed`
- hollow marker: `planned` (not yet reached)
- warning marker: `blocked` (blocked or risky)
- check marker: `decided`

If rendering a graph, include only topics, projects, concepts, decisions, and risks.

## CLOSE

1. Process the final transcript delta.
2. Write the meeting summary using the template below.
3. Extract decisions, action items, owners, deadlines, and open questions.
4. Update the user's system of record (CRM, issue tracker, notes folder, or ticket).
5. Draft the follow-up message.
6. Produce a sanitized export if requested (see Privacy Rules).

```markdown
# Meeting Summary

## Outcome

## Decisions

## Action Items

| Item | Owner | Due | Status |
|---|---|---|---|

## Open Questions

## Follow-up Draft
```

## Privacy Rules

Strip from any sanitized export: raw transcripts, personal names/emails/handles/phones, pricing/revenue/pipeline secrets, private repo paths or URLs, auth tokens, meeting or calendar links, and private prompts or routing rules.

Use placeholders instead: `Participant A`, `Company X`, `~/workspace/crm`, `https://example.com/private-doc`.

## Quality Bar

Done when the dashboard opens locally, tabs render without console errors, close summary separates decisions from action items, and any sanitized export is labeled as sanitized.
