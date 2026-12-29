+++
id = "0000"
title = "What changes, in one line"
tier = "T2"
+++

<!-- One page. Copy to specs/0000-short-name.md. Cut any sentence that would not change what gets built.
     Freeze it with: sdlc-gates approve specs/0000-short-name.md --by <your GitHub login> -->

## Intent

Who has what problem, and what is different for them afterwards. A person owns this section.

## Limits

What must stay true: compatibility, cost, latency, data that must not move.

## Assumptions

Decisions already made, so that nobody makes them silently: "cursor pagination, not offset". Before approval, ask
the agent what it is assuming and what is ambiguous, and settle each point here. Link the spike if there is one.

## Acceptance criteria

- AC1: One observable result, written so that a test or eval can fail on it.
- AC2: The error path that matters most.

## Failure cases

Required for T3. What could go wrong in use, how you would notice, and how you would undo it.

## Out of scope

What a helpful agent might add that you do not want.
