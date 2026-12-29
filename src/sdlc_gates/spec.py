"""Specs: written first, sized to the risk, frozen at approval (playbook ch. 7).

Approval stores a fingerprint of the spec. If the spec turns out wrong
mid-build, the rule is to stop and re-scope: an edited spec no longer
matches its fingerprint, so the gate stays red until a person approves the
new version.
"""

from __future__ import annotations

import hashlib
import re
import tomllib
from dataclasses import dataclass, replace
from datetime import date

from .policy import TIERS, Policy, at_least

SECTIONS = {
    "T2": ("Intent", "Limits", "Assumptions", "Acceptance criteria", "Out of scope"),
    "T3": ("Intent", "Limits", "Assumptions", "Acceptance criteria", "Failure cases", "Out of scope"),
}
_FRONT = re.compile(r"\A\+\+\+\n(.*?)\n\+\+\+\n(.*)\Z", re.DOTALL)
_HEADING = re.compile(r"^## +(.+?) *$", re.MULTILINE)
_CRITERION = re.compile(r"^- (AC\d+): *(\S.*)$", re.MULTILINE)
_PROOF = re.compile(r"proves: ?(\d{4})-(AC\d+)\b")
_KEYS = {"id", "title", "tier", "approved_by", "approved_on", "approved_hash"}


class SpecError(ValueError):
    """The file is not a readable spec."""


@dataclass(frozen=True)
class Spec:
    id: str
    title: str
    tier: str
    body: str
    approved_by: str = ""
    approved_on: str = ""
    approved_hash: str = ""

    @property
    def fingerprint(self) -> str:
        text = "\n".join((self.id, self.title, self.tier, self.body.strip()))
        return hashlib.sha256(text.encode()).hexdigest()[:16]

    @property
    def criteria(self) -> dict[str, str]:
        return dict(_CRITERION.findall(self.sections().get("Acceptance criteria", "")))

    def sections(self) -> dict[str, str]:
        parts = _HEADING.split(self.body)
        return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}

    def render(self) -> str:
        head = "\n".join(
            f"{k} = {_toml(getattr(self, k))}"
            for k in ("id", "title", "tier", "approved_by", "approved_on", "approved_hash")
        )
        return f"+++\n{head}\n+++\n{self.body}"


def _toml(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def parse_spec(text: str) -> Spec:
    m = _FRONT.match(text.replace("\r\n", "\n"))
    if not m:
        raise SpecError("spec must start with a +++ block of TOML")
    try:
        head = tomllib.loads(m.group(1))
    except tomllib.TOMLDecodeError as e:
        raise SpecError(f"spec header is not valid TOML: {e}") from e
    if set(head) - _KEYS:
        raise SpecError(f"unknown header keys {sorted(set(head) - _KEYS)}")
    if not all(isinstance(v, str) for v in head.values()):
        raise SpecError("every header value must be a quoted string")
    if not re.fullmatch(r"\d{4}", head.get("id", "")):
        raise SpecError("id must be four digits, such as \"0001\"")
    if head.get("tier") not in TIERS:
        raise SpecError(f"tier must be one of {', '.join(TIERS)}")
    if not head.get("title"):
        raise SpecError("title is missing")
    return Spec(body=m.group(2), **head)


def approve(spec: Spec, by: str, on: date) -> Spec:
    if not by.strip():
        raise SpecError("approval needs a named person")
    return replace(spec, approved_by=by, approved_on=on.isoformat(), approved_hash=spec.fingerprint)


def content_problems(spec: Spec, policy: Policy) -> list[str]:
    """What is wrong with the spec as writing, before anyone approves it."""
    problems = []
    sections = spec.sections()
    for name in SECTIONS.get(spec.tier, ()):
        if not sections.get(name):
            problems.append(f"section '{name}' is missing or empty")
    found = _CRITERION.findall(sections.get("Acceptance criteria", ""))
    ids = [cid for cid, _ in found]
    if not ids:
        problems.append("no acceptance criteria: write them as '- AC1: ...'")
    for cid in sorted({i for i in ids if ids.count(i) > 1}):
        problems.append(f"{cid} is used twice")
    words = len(spec.body.split())
    if words > policy.max_spec_words:
        problems.append(
            f"{words} words, limit {policy.max_spec_words}: split the change, not the font size"
        )
    return problems


def approval_problems(spec: Spec, change_tier: str, policy: Policy) -> list[str]:
    problems = []
    if not at_least(spec.tier, change_tier):
        problems.append(f"written for {spec.tier}, but the change is {change_tier}")
    if not (spec.approved_by and spec.approved_on and spec.approved_hash):
        problems.append("not approved")
    elif spec.approved_hash != spec.fingerprint:
        problems.append("changed after approval: stop, re-scope and approve the new version")
    named = policy.requirement(change_tier).approvers
    if spec.approved_by and named and spec.approved_by not in named:
        problems.append(f"approved by {spec.approved_by}, who is not a {change_tier} approver")
    return problems


def proof_problems(spec: Spec, proof_texts: dict[str, str]) -> list[str]:
    """Every criterion needs a test or eval that names it, and every name must be real."""
    claimed: dict[str, str] = {}
    for path, text in sorted(proof_texts.items()):
        for sid, cid in _PROOF.findall(text):
            if sid == spec.id:
                claimed.setdefault(cid, path)
    problems = [
        f"{cid} has no test or eval marked 'proves: {spec.id}-{cid}'"
        for cid in spec.criteria
        if cid not in claimed
    ]
    problems += [
        f"{path} claims to prove {cid}, which the spec does not have"
        for cid, path in sorted(claimed.items())
        if cid not in spec.criteria
    ]
    return problems
