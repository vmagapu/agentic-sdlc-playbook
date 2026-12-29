from dataclasses import replace
from datetime import date

import pytest

from sdlc_gates.gate import Change, check, load_reviews
from sdlc_gates.policy import Assessment, parse_policy
from sdlc_gates.spec import SpecError, approve, content_problems, parse_spec

POLICY = parse_policy('[tiers.T3]\napprovers = ["lead"]\n[tiers.T1]\napprovals = 1\n')
TEXT = """+++
id = "9001"
title = "Refund limits"
tier = "T3"
+++

## Intent
Stop refunds above the original charge.
## Limits
No schema change.
## Assumptions
One currency.
## Acceptance criteria
- AC1: A refund above the charge is rejected.
- AC2: A partial refund is accepted.
## Failure cases
Rounding. Undo with the flag.
## Out of scope
Chargebacks.
"""
DRAFT = parse_spec(TEXT)
APPROVED = approve(DRAFT, "lead", date(2027, 1, 4))
PROOFS = {"tests/t.py": "# proves: 9001-AC1\n# proves: 9001-AC2\n"}
NAMES_SPEC = Change(description="Spec: 9001")


def run(tier="T3", spec=APPROVED, change=NAMES_SPEC, proofs=PROOFS, policy=POLICY, changed=()):
    specs = {spec.id: spec} if spec else {}
    return check(Assessment(tier), policy, change, specs, list(changed), proofs)


def test_approved_and_proven_change_passes():
    assert run().passed
    assert run(change=Change(), changed=["9001"]).passed  # the diff itself carries the spec


def test_trivial_change_needs_nothing():
    assert run("T0", spec=None, change=Change(), proofs={}).passed


def test_significant_change_needs_an_approved_spec():  # proves: 0001-AC3
    assert not run("T2", spec=None, change=Change()).passed
    assert not run("T2", spec=None).passed  # names a spec that does not exist
    assert any("not approved" in f for f in run("T2", spec=DRAFT).failures)


def test_critical_change_needs_a_named_approver():  # proves: 0001-AC3
    stranger = approve(DRAFT, "someone", date(2027, 1, 4))
    assert not run("T3", spec=stranger).passed


def test_spec_must_be_written_for_the_tier():  # proves: 0001-AC3
    light = approve(replace(DRAFT, tier="T2"), "lead", date(2027, 1, 4))
    assert run("T2", spec=light).passed
    assert not run("T3", spec=light).passed


@pytest.mark.parametrize(
    "edit",
    [
        lambda s: replace(s, body=s.body.replace("rejected", "logged")),
        lambda s: replace(s, title="Refund rules"),
        lambda s: replace(s, tier="T2"),
    ],
)
def test_editing_an_approved_spec_reopens_it(edit):  # proves: 0001-AC4
    edited = edit(APPROVED)
    assert any("changed after approval" in f for f in run("T2", spec=edited).failures)
    assert run("T2", spec=approve(edited, "lead", date(2027, 1, 5))).passed


def test_approval_survives_saving_and_reloading():  # proves: 0001-AC4
    assert parse_spec(APPROVED.render()) == APPROVED
    assert parse_spec(APPROVED.render().replace("\n", "\r\n")).fingerprint == APPROVED.fingerprint


def test_every_criterion_needs_a_proof():  # proves: 0001-AC5
    assert not run(proofs={"tests/t.py": "# proves: 9001-AC1"}).passed
    assert not run(proofs={"tests/t.py": "# proves: 9001-AC1\n# proves: 9001-AC22"}).passed


def test_proof_of_an_unknown_criterion_fails():  # proves: 0001-AC5
    stale = PROOFS["tests/t.py"] + "# proves: 9001-AC7"
    assert any("AC7" in f for f in run(proofs={"tests/t.py": stale}).failures)


def review(user, state, commit="new", at="2027-01-04T10:00:00Z"):
    return {"user": {"login": user}, "state": state, "commit_id": commit, "submitted_at": at}


@pytest.mark.parametrize(
    "reviews, passes",
    [
        ([review("ann", "APPROVED")], True),
        ([], False),
        ([review("ann", "APPROVED", commit="old")], False),
        ([review("author", "APPROVED")], False),
        ([review("ann", "COMMENTED")], False),
        ([review("ann", "APPROVED"), review("ann", "COMMENTED", at="2027-01-04T11:00:00Z")], True),
        ([review("ann", "APPROVED"), review("ann", "CHANGES_REQUESTED", at="2027-01-04T11:00:00Z")], False),
        ([review("ann", "APPROVED"), review("ann", "DISMISSED", at="2027-01-04T11:00:00Z")], False),
    ],
)
def test_which_approvals_count(reviews, passes):  # proves: 0001-AC6
    change = Change("Problem: x\nFixed when: y", author="author", head="new", reviews=tuple(reviews))
    assert run("T1", change=change).passed is passes


def test_named_review_must_come_from_that_person():  # proves: 0001-AC6
    policy = parse_policy('[tiers.T3]\napprovals = 1\napprovers = ["lead"]\n')
    by = lambda who: replace(NAMES_SPEC, head="new", reviews=(review(who, "APPROVED"),))
    assert not run(policy=policy, change=by("ann")).passed
    assert run(policy=policy, change=by("lead")).passed


def test_paged_reviews_are_flattened():
    assert len(load_reviews('[[{"id": 1}], [{"id": 2}]]')) == 2


def test_routine_change_needs_the_two_lines():
    policy = parse_policy('[tiers.T3]\napprovers = ["lead"]\n')
    assert run("T1", policy=policy, change=Change("Problem: x\nFixed when: y")).passed
    assert not run("T1", policy=policy, change=Change("Problem: x\nFixed when:\n")).passed


def test_incomplete_specs_are_named():
    assert content_problems(DRAFT, POLICY) == []
    assert content_problems(parse_spec(TEXT.replace("Rounding. Undo with the flag.\n", "")), POLICY)
    assert content_problems(parse_spec(TEXT.replace("One currency.\n", "")), POLICY)
    assert content_problems(parse_spec(TEXT.replace("AC2", "AC1")), POLICY)
    assert content_problems(parse_spec(TEXT + "word " * 600), POLICY)


@pytest.mark.parametrize("old, new", [("+++\n", ""), ('"T3"', '"T8"'), ('"9001"', '"1"'), ("title", "titel")])
def test_unreadable_spec_is_an_error(old, new):  # proves: 0001-AC8
    with pytest.raises(SpecError):
        parse_spec(TEXT.replace(old, new))
