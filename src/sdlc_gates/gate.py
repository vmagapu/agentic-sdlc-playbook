"""The change gate: one answer for one change, with every reason it is red."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

from .policy import Assessment, Policy, at_least
from .spec import Spec, approval_problems, content_problems, proof_problems

_SPEC_REF = re.compile(r"^Spec: *(\d{4})\s*$", re.MULTILINE)
_NOTE = {name: re.compile(rf"^{name}: *\S", re.MULTILINE) for name in ("Problem", "Fixed when")}


@dataclass(frozen=True)
class Change:
    """Everything the gate knows about a change besides its files."""

    description: str = ""
    author: str = ""
    head: str = ""
    reviews: tuple[dict, ...] = ()


@dataclass(frozen=True)
class Result:
    assessment: Assessment
    failures: tuple[str, ...]

    @property
    def passed(self) -> bool:
        return not self.failures

    def summary(self) -> str:
        lines = [f"Risk tier: {self.assessment.tier}"]
        for p in self.assessment.drivers()[:10]:
            lines.append(f"  {p.path}: {p.reason}")
        lines.append("GATE PASS" if self.passed else "GATE FAIL")
        lines += [f"  - {f}" for f in self.failures]
        return "\n".join(lines)


def load_reviews(text: str) -> tuple[dict, ...]:
    """Reviews as GitHub returns them. `gh api --paginate --slurp` nests pages."""
    data = json.loads(text)
    flat = [r for page in data for r in (page if isinstance(page, list) else [page])]
    return tuple(flat)


def approvals(change: Change) -> set[str]:
    """People whose latest verdict approves the latest commit.

    Comments do not withdraw an approval. An approval of an older commit does
    not count, because nobody has reviewed what was pushed since.
    """
    latest: dict[str, dict] = {}
    for r in sorted(change.reviews, key=lambda r: r.get("submitted_at") or ""):
        user = (r.get("user") or {}).get("login")
        if user and r.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
            latest[user] = r
    return {
        user
        for user, r in latest.items()
        if r["state"] == "APPROVED" and r.get("commit_id") == change.head and user != change.author
    }


def _review_failures(tier: str, policy: Policy, change: Change) -> list[str]:
    need = policy.requirement(tier)
    if not need.approvals:
        return []
    got = approvals(change)
    failures = []
    if len(got) < need.approvals:
        failures.append(f"{tier} needs {need.approvals} approval(s) on the latest commit, has {len(got)}")
    if need.approvers and not got & set(need.approvers):
        failures.append(f"{tier} needs approval from one of: {', '.join(need.approvers)}")
    return failures


def _spec_failures(
    tier: str,
    policy: Policy,
    change: Change,
    specs: dict[str, Spec],
    changed_specs: list[str],
    proof_texts: dict[str, str],
) -> list[str]:
    named = _SPEC_REF.findall(change.description)
    ids = sorted(set(named or changed_specs))
    if not ids:
        return [f"{tier} needs a spec: add 'Spec: 0001' to the description"]
    failures = []
    for sid in ids:
        spec = specs.get(sid)
        if spec is None:
            failures.append(f"spec {sid} does not exist")
            continue
        problems = (
            content_problems(spec, policy)
            + approval_problems(spec, tier, policy)
            + proof_problems(spec, proof_texts)
        )
        failures += [f"spec {sid}: {p}" for p in problems]
    return failures


def check(
    assessment: Assessment,
    policy: Policy,
    change: Change,
    specs: dict[str, Spec],
    changed_specs: list[str],
    proof_texts: dict[str, str],
) -> Result:
    tier = assessment.tier
    failures = _review_failures(tier, policy, change)
    if at_least(tier, "T2"):
        failures += _spec_failures(tier, policy, change, specs, changed_specs, proof_texts)
    elif tier == "T1":
        failures += [
            f"T1 needs a '{name}: ...' line in the description"
            for name, pattern in _NOTE.items()
            if not pattern.search(change.description)
        ]
    return Result(assessment, tuple(failures))
