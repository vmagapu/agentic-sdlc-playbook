import importlib.util
from pathlib import Path

EXAMPLE = Path(__file__).parents[1] / "examples" / "eval-gate"
_spec = importlib.util.spec_from_file_location("run_evals", EXAMPLE / "run_evals.py")
run_evals = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(run_evals)


def test_committed_baseline_passes():
    assert run_evals.main([]) == 0


def test_worse_version_is_blocked(tmp_path, capsys):  # proves: 0001-AC7
    worse = tmp_path / "policy.toml"
    worse.write_text((EXAMPLE / "policy.toml").read_text().replace('"prompts/**"', '"prompt/**"'))
    assert run_evals.main(["--policy", str(worse)]) == 1
    assert "prompt-typo" in capsys.readouterr().out


def test_removing_a_failing_case_is_blocked(tmp_path, capsys):  # proves: 0001-AC7
    """The quiet way to go green: accept a failure, then delete the case."""
    worse, cases, baseline = (tmp_path / n for n in ("p.toml", "c.jsonl", "b.json"))
    worse.write_text((EXAMPLE / "policy.toml").read_text().replace('"prompts/**"', '"prompt/**"'))
    args = ["--policy", str(worse), "--cases", str(cases), "--baseline", str(baseline)]
    lines = (EXAMPLE / "cases.jsonl").read_text().splitlines()
    cases.write_text("\n".join(lines))
    run_evals.main([*args, "--record"])
    cases.write_text("\n".join(line for line in lines if "prompt-typo" not in line))
    assert run_evals.main(args) == 1
    assert "cases removed" in capsys.readouterr().out
