---
name: to-prd
description: Synthesize the current conversation and repo state into PRD.md without an interview (one testing-seams check only).
disable-model-invocation: true
---

# To PRD

Synthesize the current conversation and repo context into `PRD.md` with zero interview questions, except the single testing-seams check in Step 2.

## Process

1. Explore the repo unless already explored in this session. Use the project domain glossary throughout the PRD and respect ADRs in touched areas. Done when you can name the touched modules and glossary terms.

2. Sketch the seams where the feature will be tested. Prefer existing seams over new ones, use the highest seam possible, and keep the seam count minimal (ideally one). Propose new seams only when needed.

   Ask the human once to confirm these testing seams match expectations.

3. Write `PRD.md` at the repo root using the template below.

<prd-template>

## Problem Statement

The problem from the user's perspective.

## Solution

The solution from the user's perspective.

## User Stories

Exhaustive numbered list of user stories in this format:

1. As a <actor>, I want to <action>, so that <benefit>

<user-story-example>
1. As a mobile bank customer, I want to see the balance on my accounts, so that I can make better informed decisions about my spending
</user-story-example>

## Implementation Decisions

Decisions made for implementation:
- Modules to build or modify
- Module interfaces to change
- Technical clarifications from the human
- Architectural decisions, schema changes, API contracts, key interactions

Avoid specific file paths or code snippets that go stale. Exception: if a prototype produced a snippet encoding a decision more precisely than prose (state machine, reducer, schema, type shape), inline only the decision-rich excerpt under the relevant decision and note it came from a prototype.

## Testing Decisions

- What makes a good test here (external behavior only, not implementation details)
- Modules to test
- Prior art (similar tests already in the repo)

## Out of Scope

## Further Notes

</prd-template>
