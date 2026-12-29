"""A complete eval gate built on evalgate. Exits 1 when the change should not ship.

    python run_evals.py                 compare with the committed baseline
    python run_evals.py --record        accept the current scores as the baseline

The system under test is a risk policy, because it is free to run and this
repository depends on it. To gate a model, replace `answer` with your agent
and `JUDGE` with a judge you have calibrated. The rest stays the same.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from evalgate import gate
from evalgate.cases import EvalCase, load_cases
from evalgate.judges import ExactMatch
from evalgate.runner import run_suite

from sdlc_gates.policy import assess, parse_policy

HERE = Path(__file__).parent
JUDGE = ExactMatch()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", type=Path, default=HERE / "policy.toml")
    parser.add_argument("--cases", type=Path, default=HERE / "cases.jsonl")
    parser.add_argument("--baseline", type=Path, default=HERE / "baseline.json")
    parser.add_argument("--report", type=Path, help="also save the scores here, for review")
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args(argv)

    policy = parse_policy(args.policy.read_text(encoding="utf-8"))

    def answer(case: EvalCase) -> str:
        return assess(case.input.split(), policy).tier

    report = run_suite(answer, load_cases(args.cases), JUDGE)
    print(report.summary())
    if args.report:
        report.save(args.report)
    if args.record:
        report.save(args.baseline)
        print(f"Baseline recorded in {args.baseline}. Review its diff like code.")
        return 0

    baseline = gate.load_baseline(args.baseline)
    result = gate.check(report, baseline)
    failures = list(result.failures)
    # evalgate 0.1 ignores a removed case if that case was already failing.
    removed = sorted(set(baseline["scores"]) - set(report.scores()))
    if removed:
        failures.append(f"cases removed since the baseline: {removed}")
    if baseline["judge"] != report.judge_name:
        failures.append(f"judge changed from {baseline['judge']} to {report.judge_name}")

    print("GATE PASS" if not failures else "GATE FAIL\n" + "\n".join(f"  - {f}" for f in failures))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
