"""The documents have to match the data and each other."""

import re
from pathlib import Path
from urllib.parse import unquote

import pytest

from experiments.results import README, update

PAGES = [README, Path("CHANGELOG.md"), Path("sql/README.md"), *Path("docs").rglob("*.md")]


def jump_targets(page: Path) -> set[str]:
    """GitHub builds them from the titles: small letters, no signs, spaces become dashes."""
    titles = re.findall(r"^#+ (.+)$", page.read_text(encoding="utf-8"), flags=re.M)
    # \ufe0f is the invisible second half of some icons. GitHub keeps it.
    return {re.sub(r"[^\w\ufe0f -]", "", title.lower()).replace(" ", "-") for title in titles}


def test_the_numbers_in_the_readme_are_up_to_date():
    text = README.read_text(encoding="utf-8")
    assert update(text) == text, "run: python -m experiments.results"


@pytest.mark.parametrize("page", PAGES, ids=str)
def test_every_link_leads_somewhere(page):
    text = page.read_text(encoding="utf-8")
    links = re.findall(r"\]\(([^)]+)\)", text) + re.findall(r'(?:href|src)="([^"]+)"', text)
    for link in links:
        if link.startswith("http"):
            continue
        name, _, jump = link.partition("#")
        target = page.parent / name if name else page
        assert target.exists(), link
        assert not jump or unquote(jump) in jump_targets(target), link


@pytest.mark.parametrize("page", PAGES, ids=str)
def test_all_tables_have_the_same_width(page):
    text = page.read_text(encoding="utf-8")
    assert not re.search(r"^\|[ :-]+\|", text, flags=re.M), "use experiments.report.table"
    for head in re.findall(r"<table>\n<tr>(.*?)</tr>", text):
        assert sum(int(width) for width in re.findall(r'width="(\d+)"', head)) == 840
