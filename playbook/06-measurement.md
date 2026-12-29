# 6 · Measurement: Proving It — Without Fooling Yourself

If the transformation worked, delivery metrics moved. If you can't show that, it didn't work — it was just exciting. I made a measured **~40% developer-productivity improvement** the headline of an organizational transformation, and the only reason that number survived scrutiny (including, later, due-diligence-grade scrutiny) is that the measurement system was designed before the rollout, not reverse-engineered after it.

## The non-negotiables

**1. Baseline first.** Capture 8–12 weeks of pre-rollout data before any lighthouse team starts. Progress is always *against where we started*, cohort by cohort as teams onboard. Without a baseline you have anecdotes with axes.

**2. Operational data, not surveys.** Instrument the delivery system itself — the DORA four (deployment frequency, lead time for changes, change failure rate, time to restore) from your VCS/CI/incident tooling, plus flow metrics (cycle time per change class, review latency). Self-reported productivity measures enthusiasm, and enthusiasm is not the thing you promised the board.

**3. Team-level, never individual.** This is both ethics and statistics: individual-level AI metrics invite surveillance, gaming, and fear — and the unit that ships is the team anyway. Publish team-level trends, reviewed with the teams themselves, with HR and Legal briefed on exactly what is and is not collected. The first time an engineer believes the telemetry ranks them personally, you lose the honesty of the entire dataset.

**4. Quality and cost move with speed, or the speed is fake.** Velocity that arrives with rising change-failure rate is borrowing from next quarter. The scorecard is one page, five families, reviewed monthly:

| Family | Representative metrics |
|---|---|
| Speed | Deployment frequency, lead time, cycle time by tier, time waiting for review |
| Quality | Change failure rate, escaped defects, eval pass rates & baseline trend, rework on agent-written changes |
| Reliability | MTTR, incident rate on agent-authored vs. human-authored changes, planning accuracy |
| Adoption | Weekly active agentic workflows per team (behavioral, not license counts) |
| Cost | Model spend per team/feature, total cost per merged change, eval spend |

One scorecard. The same one for the C-suite and the teams — two versions of the truth is zero versions of the truth.

## From a Scrum dashboard to an agentic scorecard

Many Scrum organizations already run a dashboard with some version of these five numbers. Start from it. It is your baseline, and most of it survives.

| On the dashboard today | With agents | Why |
|---|---|---|
| **Cycle time** | Keep. Split it by risk tier, and show time waiting for review | One average hides the change. Routine work speeds up while critical work queues for a reviewer |
| **Planning accuracy** | Keep, as a sign of predictability | It shows whether the team can still commit when output becomes uneven. Read it next to throughput, because it also rises when a team commits to less |
| **Escaped defects** | Keep. Show the count as well as the rate, and add change failure rate | If the rate is the share of bugs found after release, catching more bugs early lowers it even when just as many escape |
| **Story points per engineer** | Drop | Points estimate effort, and agents change the effort. The trend stops meaning anything, in either direction |
| **Cost per story point** | Replace with total cost per merged change, by tier: people, model spend and eval spend | It inherits the problem with points. It is also a unit cost, not a return, so do not label it ROI |

Two numbers are new:

- **Eval pass rate** against the baseline, because tests alone do not show whether AI behavior got worse (ch. 3).
- **Rework on agent-written changes:** the share that is reverted or largely rewritten within 30 days. This is where speed that was not real shows up first.

**Making the switch.** Run the old and new numbers side by side for the length of your baseline, then retire the point-based ones. Do not convert points into the new metrics. The conversion rate would be invented, and every trend after it would inherit the invention.

## Honest-number discipline

- **State the counterfactual plainly.** "~40% improvement in lead time against the pre-rollout baseline, sustained across N teams over M months, while change-failure rate held flat" — every clause auditable. Round with a tilde; precision you can't defend is a credibility grenade with a slow fuse.
- **Expect and report the J-curve.** Weeks 2–6 of any team's onboarding typically *degrade* throughput while habits rebuild. Report it rather than hiding it; a dip you predicted builds trust, a dip you concealed destroys it.
- **Separate adoption effects from selection effects.** Lighthouse teams were chosen to succeed. The number that convinces skeptics is the one from the teams that adopted *by default*, cohort-adjusted.
- **Attribute conservatively.** If a platform migration, a reorg, or a hiring wave overlapped your rollout, say so and bound the claim. A smaller number you can defend in any room beats a bigger one you have to defend with charisma.
- **Watch for Goodhart.** Any single metric made a target will be gamed — deployment frequency pumps with micro-deploys, cycle time with ticket-splitting. The five-family scorecard is the defense: gaming one family shows up as distortion in another.

## The question this chapter must answer

Every quarter, in one sentence, with evidence: *"Are we shipping better software, faster, at acceptable cost and risk, than we were before — and how do we know?"* When that sentence is boring to produce, the measurement system is done. When it's exciting to produce, it isn't measurement yet — it's advocacy.
