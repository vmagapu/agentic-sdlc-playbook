# 8 · From Scrum to Agentic Delivery

Most teams asking about agents already run Scrum, so their first question is what happens to the sprint.

The position: **keep the sprint, change what flows through it, and do not drop Scrum on day one.** If you change the process and the tools together and results move, you cannot tell which one did it.

This chapter is a map to argue with, not a case study. Test it against your own team's numbers (ch. 6).

## What breaks first

Scrum does not say how fast code gets written, but most teams' habits assume it is the slow part. They estimate it, plan around it and measure it. Agents make it the fast part. Two other things become slow: deciding precisely what to build, and reviewing what was built.

A team that adds agents and changes nothing else sees this within a few sprints. Coding finishes early, review queues grow, and unclear tickets come back as finished work that nobody wanted.

## The map

Scrum's own parts, as the [Scrum Guide](https://scrumguides.org/scrum-guide.html) defines them:

| Scrum | With agents |
|---|---|
| **Sprint** | Stays, as a rhythm for planning and feedback. It stops being a release schedule |
| **Sprint Planning** | Plans around review and decision capacity, not coding capacity |
| **Daily Scrum** | Looks at specs waiting for a decision and changes waiting for review |
| **Sprint Review** | Largely unchanged. Showing real users real work matters more when building is cheap |
| **Sprint Retrospective** | Also fixes the system: specs that misled, evals that missed, tiers that were wrong |
| **Product Backlog** and Product Goal | Same purpose. Items near the top gain a risk tier and, for T2 and T3, a spec |
| **Sprint Backlog** and Sprint Goal | Same purpose. The goal matters more, because an agent will happily finish work that does not serve it |
| **Increment** and Definition of Done | Done adds: every acceptance criterion has a passing test or eval, and the tier's review has happened |
| **Product Owner** | Owns the intent section of every spec. Vague intent now costs more, because it gets built |
| **Developers** | Specify, direct agents and verify. They still own quality |
| **Scrum Master** | Watches the new bottlenecks: the review queue and the decision queue |

Habits that many teams add, but the Scrum Guide does not require:

| Habit | With agents |
|---|---|
| Backlog refinement meetings | Become spec writing, with the tier set at the same time |
| Definition of Ready | An approved spec for T2 and T3, and two lines for T1 |
| Story points and velocity | Retire them once cycle time by tier and change failure rate are in place. Points estimate effort, and effort is no longer what limits you. [Chapter 6](06-measurement.md) covers the rest of the dashboard |
| Status round in the daily | Drop it. The board and the pull requests already show status |

## The transition

**Step 1: Keep everything, add tiers and specs.** Add a risk tier to every item on the existing board. Write a one-page spec for T2 and T3 (ch. 7). Do not touch the events. Start recording cycle time by tier next to velocity, because you need the baseline before anything else changes.

*Move on when* the team agrees on tiers without much debate, and specs are approved before work starts.

**Step 2: Change what done means.** Add tests and evals for every criterion to the Definition of Done (ch. 3). Put a limit on how much work can wait for review, and when it is reached, people review before they start anything new. Plan the sprint around that limit.

*Move on when* the review queue stays within its limit, and change failure rate is no worse than the baseline.

**Step 3: Let low-risk work flow.** Release T0 and T1 changes as soon as they pass their gates. This is still Scrum: the guide says the Sprint Review should never be a gate to releasing value. T2 and T3 follow their own gates. The sprint keeps its planning, review and retrospective. Now stop reporting velocity.

Some teams will find the sprint itself no longer earns its place and move to continuous flow. That is a fine result if the numbers led there. It is a poor starting point.

## How it goes wrong

- **Counting agent output as velocity.** Points go up, nothing reaches users faster, and everyone feels productive.
- **Treating review as spare-time work.** It is now the main constraint. If it is not in the plan, it is not going to happen.
- **Turning specs into a phase.** A sprint of writing specs followed by a sprint of building is waterfall with better tools. Write each spec just before its work starts.
- **Keeping every event and adding new ones.** Each new gate should remove a meeting or a manual check. If the calendar only grows, stop and cut.
