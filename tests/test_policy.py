import pytest

from sdlc_gates.policy import PolicyError, assess, matches, parse_policy

POLICY = """
[[rule]]
tier = "T3"
paths = ["payments/**"]
reason = "money"
[[rule]]
tier = "T0"
paths = ["docs/**", "**/*.md"]
reason = "docs"
[tiers.T3]
approvers = ["lead"]
"""


def tier(*paths, escalate=None, policy=POLICY):
    return assess(list(paths), parse_policy(policy), escalate).tier


def test_highest_path_sets_the_tier():  # proves: 0001-AC1
    assert tier("docs/a.md") == "T0"
    assert tier("docs/a.md", "payments/x.py") == "T3"
    assert tier("payments/README.md") == "T3"  # matches both rules


def test_unlisted_path_gets_the_default():  # proves: 0001-AC1
    assert tier("new_folder/x.py") == "T2"
    assert tier("docs/a.md", "new_folder/x.py") == "T2"


def test_gate_files_are_always_critical():  # proves: 0001-AC2
    lenient = POLICY.replace('"docs/**"', '".sdlc/**", ".github/**"')
    assert tier(".sdlc/policy.toml", policy=lenient) == "T3"
    assert tier(".github/workflows/gates.yml", policy=lenient) == "T3"


def test_escalation_only_raises():  # proves: 0001-AC2
    assert tier("docs/a.md", escalate="T2") == "T2"
    assert tier("payments/x.py", escalate="T0") == "T3"


@pytest.mark.parametrize(
    "path, pattern, expected",
    [
        ("a/b.py", "a/*", True),
        ("a/b/c.py", "a/*", False),
        ("a/b/c.py", "a/**", True),
        ("x/pii/y.py", "**/pii/**", True),
        ("pii/y.py", "**/pii/**", True),
        ("payments2/x.py", "payments/**", False),
        ("a+b.py", "a+b.py", True),
    ],
)
def test_globs(path, pattern, expected):
    assert matches(path, pattern) is expected


@pytest.mark.parametrize(
    "broken",
    [
        "not toml [",
        POLICY.replace('"T0"', '"T9"'),
        POLICY.replace("approvers", "approvrs"),
        POLICY.replace('approvers = ["lead"]', ""),
        POLICY + "approvals = true",
        POLICY.replace('reason = "docs"', ""),
    ],
)
def test_untrustworthy_policy_is_an_error(broken):  # proves: 0001-AC8
    with pytest.raises(PolicyError):
        parse_policy(broken)


def test_empty_change_is_an_error():  # proves: 0001-AC8
    with pytest.raises(PolicyError):
        tier()
