"""Command line: `check` in CI, `tier` before you start, `approve` to freeze a spec."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

from .gate import Change, check, load_reviews
from .policy import TIERS, Policy, PolicyError, assess, highest, matches, parse_policy
from .spec import Spec, SpecError, approve, content_problems, parse_spec

POLICY = ".sdlc/policy.toml"


def _git(root: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8"
    )
    if done.returncode:
        raise PolicyError(f"git {args[0]} failed: {done.stderr.strip()}")
    return done.stdout


def changed_paths(root: Path, base: str, head: str) -> list[str]:
    """Moves count as a delete and an add, so a file cannot leave a guarded folder quietly."""
    out = _git(root, "diff", "--name-only", "-z", "--no-renames", f"{base}...{head}")
    return [p for p in out.split("\0") if p]


def load_policy(root: Path, base: str) -> Policy:
    """The policy as it stood BEFORE the change, so a change cannot loosen its own gate.

    With no policy at the base, the change is the one adding it, which is
    always T3 because .sdlc/ is protected. Its own copy is then all there is.
    """
    if POLICY in _git(root, "ls-tree", "--name-only", base, "--", POLICY).split():
        return parse_policy(_git(root, "show", f"{base}:{POLICY}"))
    return parse_policy((root / POLICY).read_text(encoding="utf-8"))


def load_specs(root: Path) -> dict[str, Spec]:
    specs: dict[str, Spec] = {}
    for path in sorted((root / "specs").glob("[0-9]*.md")):
        try:
            spec = parse_spec(path.read_text(encoding="utf-8"))
        except SpecError as e:
            raise SpecError(f"{path.name}: {e}") from e
        if spec.id in specs or not path.name.startswith(spec.id):
            raise SpecError(f"{path.name}: id {spec.id} is reused or does not match the file name")
        specs[spec.id] = spec
    return specs


def load_proofs(root: Path, policy: Policy) -> dict[str, str]:
    tracked = [p for p in _git(root, "ls-files", "-z").split("\0") if p]
    return {
        p: (root / p).read_text(encoding="utf-8", errors="replace")
        for p in tracked
        if any(matches(p, g) for g in policy.proof_paths) and (root / p).is_file()
    }


def _escalation(labels_json: str) -> str | None:
    tiers = [label[5:] for label in json.loads(labels_json) if label[:5] == "tier:" and label[5:] in TIERS]
    return highest(*tiers) if tiers else None


def _read(path: str | None) -> str:
    return Path(path).read_text(encoding="utf-8") if path else ""


def cmd_check(args: argparse.Namespace) -> int:
    root = Path(args.root)
    policy = load_policy(root, args.base)
    paths = changed_paths(root, args.base, args.head)
    assessment = assess(paths, policy, _escalation(args.labels))
    if args.tier_only:
        print(assessment.tier)
        return 0
    specs = load_specs(root)
    changed = [sid for sid in specs if any(p.startswith(f"specs/{sid}") for p in paths)]
    change = Change(
        description=_read(args.description).replace("\r\n", "\n"),
        author=args.author,
        head=_git(root, "rev-parse", args.head).strip(),
        reviews=load_reviews(_read(args.reviews)) if args.reviews else (),
    )
    result = check(assessment, policy, change, specs, changed, load_proofs(root, policy))
    print(result.summary())
    return 0 if result.passed else 1


def cmd_approve(args: argparse.Namespace) -> int:
    path = Path(args.spec)
    spec = parse_spec(path.read_text(encoding="utf-8"))
    policy = parse_policy((Path(args.root) / POLICY).read_text(encoding="utf-8"))
    problems = content_problems(spec, policy)
    if problems:
        print("Not approved:\n" + "\n".join(f"  - {p}" for p in problems))
        return 1
    path.write_text(approve(spec, args.by, date.today()).render(), encoding="utf-8")
    print(f"Spec {spec.id} approved by {args.by}. Any later edit needs a new approval.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="sdlc-gates", description=__doc__)
    parser.add_argument("--root", default=".")
    sub = parser.add_subparsers(required=True)

    for name, tier_only in (("check", False), ("tier", True)):
        p = sub.add_parser(name)
        p.add_argument("--base", default="origin/main")
        p.add_argument("--head", default="HEAD")
        p.add_argument("--labels", default="[]", help="JSON list; 'tier:T3' raises the tier")
        p.add_argument("--description", help="file holding the pull request description")
        p.add_argument("--reviews", help="file holding GitHub's reviews JSON")
        p.add_argument("--author", default="")
        p.set_defaults(run=cmd_check, tier_only=tier_only)

    p = sub.add_parser("approve")
    p.add_argument("spec")
    p.add_argument("--by", required=True)
    p.set_defaults(run=cmd_approve)

    args = parser.parse_args(argv)
    try:
        return args.run(args)
    except (PolicyError, SpecError, OSError, ValueError) as e:
        print(f"GATE ERROR: {e}", file=sys.stderr)
        return 2  # an unreadable gate is a closed gate
