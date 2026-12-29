# 7 · Spec-Driven Development

Chapter 1 calls the spec the new bottleneck. This chapter says what to do about it.

The position: **write the spec first, size it to the risk, and turn its acceptance criteria into tests and evals.** The checks outlive the change. The prose does not have to.

## Why the spec comes first

A person given a vague ticket asks a question or fills the gap from experience. An agent fills it with something plausible, and builds it quickly. The mistake then arrives as working code, with tests that agree with it. A spec moves the argument to the point where changing your mind costs one paragraph.

It also gives the reviewer something to review against. Without a spec, the only question left is "does this code look right?", and agents are very good at code that looks right.

## How much spec

One process for every size of change is how spec-driven development earns a bad name. Let the risk tier decide (ch. 2):

| Tier | Spec |
|---|---|
| T0, trivial | None |
| T1, routine | Two lines in the pull request: the problem, and how you will know it is fixed |
| T2, significant | One page: intent, limits, assumptions, acceptance criteria, what is out of scope |
| T3, critical | One page plus failure cases, approved by a named person before any code |

One page is a limit, not a target. If the spec will not fit, the change is too big. Split the change.

## Which kind of spec

There are three levels, and teams get into trouble by not choosing:

1. **Used once.** The spec guides one change and then becomes history.
2. **Kept with the feature.** The spec is updated for as long as the feature lives.
3. **Replaces the code.** People edit only the spec, and the code is generated from it.

Choose the first, with one addition: the acceptance criteria live on as tests and evals. The second sounds better, but it creates a second description of the system that nothing forces to be true. The third needs generation to be repeatable, and it is not. What would change my mind on the third is regenerating a real service twice from one spec and getting the same behavior both times.

## Who writes what

A person owns the intent and the approval. An agent can draft the rest, and should: it is good at listing edge cases and at finding the criterion you forgot. If an agent wrote the intent, nobody has decided to build this.

The agent also owes you its assumptions. Every spec leaves decisions open, such as cursor or offset pagination, and an agent settles them silently. So the spec has an Assumptions section for decisions already made. Before you approve, have the agent list what it is assuming and what it finds ambiguous. Settle each one: write it down as an assumption, turn it into a criterion, or rule it out of scope.

A good acceptance criterion can fail. "Handles refunds correctly" cannot. "A refund above the original charge is rejected" can.

## Spike the risky unknown first

Some specs cannot be written yet, because one part might not work at all. Do not guess in the spec. Build the smallest thing that answers the question, then write the spec from what you learned.

Keep the spike as a reference and link it from the spec. A working example tells an agent more than a page of prose, provided comments mark two things: which parts prove the approach, and which are shortcuts. Without those comments the agent copies the shortcuts too.

**The spike never ships.** The real code is written from the spec, and passes the same gates as any other change.

Keeping the spike, and listing assumptions in the spec, are ideas from Gregor Ojstersek's article on [how the Larridin team works](https://newsletter.eng-leadership.com/p/how-to-do-spec-driven-development).

## When the spec is wrong

It will be, sometimes, halfway through the build. **Stop and re-scope.** Do not edit the spec to match what the code turned out to do and carry on.

Editing as you go feels faster, and it removes the only fixed point in the process. The spec becomes a description of whatever was built, and every criterion passes because it was written to. Stopping has a second benefit: it makes the cost of a poor spec visible, so the next one gets more thought. This is the rule I use on my own product.

Stopping does not have to be slow. Change the spec, have the person who approved it approve the new version, and continue.

## When not to use it

- **Exploration.** If you do not know what you want, build something to find out. Write the spec once you do, and treat what you built as a spike.
- **Prototypes nobody will run in production.** If one gets promoted, it needs a spec at that moment.
- **Small fixes.** Two lines are enough.

## The mechanism

This repository enforces the chapter on itself:

- [`templates/spec.md`](../templates/spec.md) is the one-page template.
- [`specs/0001-spec-driven-gates.md`](../specs/0001-spec-driven-gates.md) is a real one: the spec for these gates.
- `sdlc-gates approve` records who approved a spec and stores a fingerprint of its text. Edit the spec afterwards and the check goes red until someone approves the new version.
- `sdlc-gates check` works out the tier from the files a change touches. For T2 and T3 it requires an approved spec, and a test or eval marked `proves: 0001-AC1` for every criterion.

What it cannot do matters as much. A marker shows that a test exists, not that the test is any good. The check cannot tell whether approval came before the code. And approval is a line of text, so anyone who can push can write it. On a team, require GitHub reviews as well, and let the mechanism carry the routine while people judge the tests.
