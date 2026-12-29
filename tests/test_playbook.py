import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
PAGES = [ROOT / "README.md", *sorted(ROOT.glob("playbook/*.md")), *sorted(ROOT.glob("templates/*.md"))]

# Every part named in the 2020 Scrum Guide.
SCRUM = [
    "Sprint", "Sprint Planning", "Daily Scrum", "Sprint Review", "Sprint Retrospective",
    "Product Backlog", "Sprint Backlog", "Increment",
    "Product Goal", "Sprint Goal", "Definition of Done",
    "Product Owner", "Developers", "Scrum Master",
]  # fmt: skip


@pytest.mark.parametrize("part", SCRUM)
def test_scrum_map_is_complete(part):  # proves: 0001-AC9
    text = (ROOT / "playbook/08-from-scrum.md").read_text(encoding="utf-8")
    table = text.split("## The map")[1].split("Habits that")[0]
    left = [row.split("|")[1].replace("*", "") for row in table.splitlines() if row.startswith("|")]
    assert any(re.search(rf"(^|and ){part}( and|$)", cell.strip()) for cell in left)


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.name)
def test_links_between_files_work(page):  # proves: 0001-AC10
    links = re.findall(r"\]\(([^)#\s]+)", page.read_text(encoding="utf-8"))
    broken = [x for x in links if not x.startswith("http") and not (page.parent / x).exists()]
    assert broken == []
