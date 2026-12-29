"""The gate against real git history: the attacks a pure function cannot see."""

import subprocess

import pytest

from sdlc_gates.cli import main

POLICY = """
[[rule]]
tier = "T3"
paths = ["payments/**"]
reason = "money"
[[rule]]
tier = "T0"
paths = ["docs/**"]
reason = "docs"
[tiers.T3]
approvers = ["lead"]
"""


@pytest.fixture
def repo(tmp_path):
    def git(*args):
        subprocess.run(["git", "-C", str(tmp_path), *args], check=True, capture_output=True)

    def write(path, text):
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text(text)

    def commit():
        git("add", "-A")
        git("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "x")

    git("init", "-q", "-b", "main")
    write(".sdlc/policy.toml", POLICY)
    write("payments/refund.py", "limit = 1\n")
    write("docs/a.md", "hello\n")
    commit()
    git("checkout", "-qb", "change")
    repo.root, repo.git, repo.write, repo.commit = tmp_path, git, write, commit
    return repo


def cli(repo, command, *args):
    return main(["--root", str(repo.root), command, "--base", "main", *args])


def test_docs_change_passes(repo):
    repo.write("docs/a.md", "bye\n")
    repo.commit()
    assert cli(repo, "check") == 0


def test_loosening_the_policy_does_not_help_the_same_change(repo, capsys):  # proves: 0001-AC2
    repo.write(".sdlc/policy.toml", POLICY.replace("payments/**", "nothing/**"))
    repo.write("payments/refund.py", "limit = 2\n")
    repo.commit()
    assert cli(repo, "check") == 1
    assert "payments/refund.py: money" in capsys.readouterr().out


def test_moving_a_file_out_of_a_guarded_folder_counts(repo, capsys):  # proves: 0001-AC2
    repo.git("mv", "payments/refund.py", "docs/refund.py")
    repo.commit()
    cli(repo, "tier")
    assert capsys.readouterr().out.strip() == "T3"


def test_label_raises_but_never_lowers(repo, capsys):  # proves: 0001-AC2
    repo.write("docs/a.md", "bye\n")
    repo.commit()
    cli(repo, "tier", "--labels", '["bug", "tier:T2"]')
    repo.write("payments/refund.py", "limit = 2\n")
    repo.commit()
    cli(repo, "tier", "--labels", '["tier:T0"]')
    assert capsys.readouterr().out.split() == ["T2", "T3"]


def test_first_policy_is_critical(repo, capsys):  # proves: 0001-AC2
    repo.git("checkout", "-q", "--orphan", "fresh")
    repo.git("rm", "-rqf", ".")
    repo.write("docs/a.md", "x\n")
    repo.commit()
    repo.git("checkout", "-qb", "adopt")
    repo.write(".sdlc/policy.toml", POLICY)
    repo.commit()
    main(["--root", str(repo.root), "tier", "--base", "fresh"])
    assert capsys.readouterr().out.strip() == "T3"


def test_approve_then_edit(repo, tmp_path):  # proves: 0001-AC4
    spec = """+++
id = "9001"
title = "Limits"
tier = "T3"
+++
## Intent
a
## Limits
b
## Assumptions
One currency.
## Acceptance criteria
- AC1: c
## Failure cases
d
## Out of scope
e
"""
    repo.write("specs/9001-limits.md", spec)
    repo.write("tests/t.py", "# proves: 9001-AC1\n")
    repo.write("payments/refund.py", "limit = 2\n")
    repo.commit()
    assert cli(repo, "check") == 1
    path = repo.root / "specs/9001-limits.md"
    assert main(["--root", str(repo.root), "approve", str(path), "--by", "lead"]) == 0
    repo.commit()
    assert cli(repo, "check") == 0
    path.write_text(path.read_text().replace("- AC1: c", "- AC1: something easier"))
    repo.commit()
    assert cli(repo, "check") == 1


def test_unreadable_inputs_close_the_gate(repo):  # proves: 0001-AC8
    assert cli(repo, "check") == 2  # nothing changed
    repo.write("docs/a.md", "bye\n")
    repo.commit()
    assert cli(repo, "check", "--labels", "not json") == 2
    assert cli(repo, "check", "--description", "missing.md") == 2
    assert main(["--root", str(repo.root), "check", "--base", "no-such-branch"]) == 2
    repo.write("specs/9001-x.md", "no header")
    assert cli(repo, "check") == 2
