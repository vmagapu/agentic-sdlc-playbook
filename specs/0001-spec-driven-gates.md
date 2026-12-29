+++
id = "0001"
title = "Playbook v0.2: risk tiers and specs enforced in CI, and the path from Scrum"
tier = "T3"
approved_by = "vmagapu"
approved_on = "2026-12-29"
approved_hash = "2ae6edde3424bcaf"
+++

## Intent

The playbook says governance should be a mechanism, not a memo, but ships no mechanism. After this change a reader can copy one policy file and one workflow, and have every pull request rated by risk and held to a spec that matches that risk. Two new chapters explain how to work this way: spec-driven development (7), and how a Scrum team gets there (8). Chapter 6 gains the matching change to a Scrum dashboard.

## Limits

- No runtime dependencies, and no network access inside the tool. The workflow fetches what the tool needs.
- Works for a single maintainer, who cannot approve their own pull requests on GitHub.
- The eval example runs in CI without an API key or model spend.

## Assumptions

- Tiers come from file paths alone. The tool does not judge what the code does.
- The policy is TOML, so Python 3.11 or later is needed.
- A spec is approved in the file itself, because a single maintainer has no second reviewer.
- A test proves a criterion by naming it in a comment.
- Teams keep Scrum at first. Chapter 8 changes what flows through the sprint before it changes the sprint.

## Acceptance criteria

- AC1: A change gets the highest tier of any path it touches, and a path that no rule covers gets the default tier.
- AC2: A change cannot lower its own tier by editing the policy, moving files or adding a label.
- AC3: A T2 or T3 change fails without an approved spec, and T3 needs an approver named in the policy.
- AC4: Editing a spec after approval turns the gate red until a person approves the new version.
- AC5: A criterion with no matching test or eval fails, and so does a test that names a criterion the spec does not have.
- AC6: Only approvals of the latest commit, by someone other than the author, count as reviews.
- AC7: The eval gate blocks a worse version, and blocks removing a case.
- AC8: If the gate cannot read its inputs, it fails.
- AC9: Chapter 8 says what happens to every Scrum event, artifact, commitment and accountability in the Scrum Guide.
- AC10: Every link between files in the playbook works.
- AC11: Chapter 6 says what happens to each common Scrum dashboard metric, and its scorecard lists every metric that is kept or added.

## Failure cases

- **The gate blocks good work.** People then route around it. T0 needs nothing and T1 needs two lines, so most changes stay cheap. Undo by removing the workflow from the required checks.
- **The gate passes bad work.** A marker shows that a test exists, not that it is a good test. A person still reviews the tests.
- **Someone forges an approval.** The spec header is text, so anyone with write access can type a name. Teams should also require GitHub reviews, which this check can count.
- **Chapter 8 reads as experience.** It is reasoning, and says so. The case study comes later, from real numbers.
- **A pull request edits the workflow itself.** Such changes are rated T3, but only branch protection can stop a workflow from being weakened.

## Out of scope

The case study, decision records and a scorecard tool, proving that code was written after approval, judging whether a spec is any good, and support for systems other than GitHub.
