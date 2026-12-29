"""Risk tiers, decided by what a change touches (playbook ch. 2).

The highest tier wins, everywhere: across the rules a path matches, across
the paths in a change, and between the computed tier and a reviewer's
escalation. Nothing in this module can lower a tier.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field

TIERS = ("T0", "T1", "T2", "T3")

# Files that define the gates. A policy cannot rate changes to itself as minor.
PROTECTED = (".sdlc/**", ".github/workflows/**")


class PolicyError(ValueError):
    """The policy cannot be trusted, so no tier can be computed from it."""


def highest(*tiers: str) -> str:
    return max(tiers, key=TIERS.index)


def at_least(tier: str, floor: str) -> bool:
    return TIERS.index(tier) >= TIERS.index(floor)


def _glob(pattern: str) -> re.Pattern[str]:
    """`*` stays inside one folder; `**` crosses folders."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(out, re.DOTALL)


def matches(path: str, pattern: str) -> bool:
    return _glob(pattern).fullmatch(path) is not None


@dataclass(frozen=True)
class Rule:
    tier: str
    paths: tuple[str, ...]
    reason: str


@dataclass(frozen=True)
class Requirement:
    approvals: int = 0                 # pull request approvals on the latest commit
    approvers: tuple[str, ...] = ()    # who may approve a spec or satisfy a named review


@dataclass(frozen=True)
class Policy:
    default_tier: str
    rules: tuple[Rule, ...]
    requirements: dict[str, Requirement]
    proof_paths: tuple[str, ...]
    max_spec_words: int = 600

    def requirement(self, tier: str) -> Requirement:
        return self.requirements.get(tier, Requirement())


@dataclass(frozen=True)
class PathTier:
    path: str
    tier: str
    reason: str


@dataclass(frozen=True)
class Assessment:
    tier: str
    paths: tuple[PathTier, ...] = field(default_factory=tuple)

    def drivers(self) -> tuple[PathTier, ...]:
        """The paths that set the tier: what a reviewer should open first."""
        return tuple(p for p in self.paths if p.tier == self.tier)


def _tier(value: object, where: str) -> str:
    if value not in TIERS:
        raise PolicyError(f"{where}: tier must be one of {', '.join(TIERS)}, got {value!r}")
    return str(value)


def _strings(value: object, where: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(isinstance(v, str) and v for v in value):
        raise PolicyError(f"{where}: expected a list of non-empty strings")
    return tuple(value)


def _known(table: dict, allowed: set[str], where: str) -> None:
    unknown = set(table) - allowed
    if unknown:  # a typo such as `approvrs` must not silently remove a gate
        raise PolicyError(f"{where}: unknown keys {sorted(unknown)}")


def parse_policy(text: str) -> Policy:
    try:
        raw = tomllib.loads(text)
    except tomllib.TOMLDecodeError as e:
        raise PolicyError(f"policy is not valid TOML: {e}") from e
    _known(raw, {"default_tier", "proof_paths", "max_spec_words", "rule", "tiers"}, "policy")

    rules = []
    for i, r in enumerate(raw.get("rule", []), 1):
        where = f"rule {i}"
        _known(r, {"tier", "paths", "reason"}, where)
        paths = _strings(r.get("paths"), f"{where} paths")
        if not paths or not r.get("reason"):
            raise PolicyError(f"{where}: needs at least one path and a reason")
        rules.append(Rule(_tier(r.get("tier"), where), paths, str(r["reason"])))

    requirements = {}
    for name, t in raw.get("tiers", {}).items():
        where = f"tiers.{name}"
        _tier(name, where)
        _known(t, {"approvals", "approvers"}, where)
        approvals = t.get("approvals", 0)
        if type(approvals) is not int or approvals < 0:
            raise PolicyError(f"{where}: approvals must be a whole number, 0 or more")
        requirements[name] = Requirement(
            approvals, _strings(t.get("approvers", []), f"{where} approvers")
        )
    if not requirements.get("T3", Requirement()).approvers:
        raise PolicyError("tiers.T3: name at least one approver; critical changes need a named person")

    words = raw.get("max_spec_words", 600)
    if type(words) is not int or words <= 0:
        raise PolicyError("max_spec_words must be a positive whole number")
    return Policy(
        default_tier=_tier(raw.get("default_tier", "T2"), "default_tier"),
        rules=tuple(rules),
        requirements=requirements,
        proof_paths=_strings(raw.get("proof_paths", ["tests/**"]), "proof_paths"),
        max_spec_words=words,
    )


def assess(paths: list[str], policy: Policy, escalate_to: str | None = None) -> Assessment:
    if not paths:
        raise PolicyError("the change touches no files, so it has no tier")
    rated = []
    for path in sorted(set(paths)):
        hits = [(r.tier, r.reason) for r in policy.rules if any(matches(path, p) for p in r.paths)]
        if any(matches(path, p) for p in PROTECTED):
            hits.append(("T3", "defines the gates themselves"))
        if not hits:
            hits = [(policy.default_tier, "no rule matches, so the default applies")]
        tier, reason = max(hits, key=lambda h: TIERS.index(h[0]))
        rated.append(PathTier(path, tier, reason))
    tier = highest(*(p.tier for p in rated))
    if escalate_to:
        tier = highest(tier, _tier(escalate_to, "escalation"))
    return Assessment(tier, tuple(rated))
