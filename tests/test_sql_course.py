"""The lessons have to run, and the checker has to give the right hint."""

import json

import pytest

from sql.__main__ import ANSWERS, EXPECTED, LESSONS, compare, describe, has_query
from taxi.queries import connect

RIGHT = [("JFK", 30), ("Harlem", 20), ("SoHo", 10)]


@pytest.mark.parametrize("path", sorted(LESSONS.glob("*.sql")), ids=lambda path: path.stem)
def test_every_lesson_gives_a_result(path):
    assert connect().execute(path.read_text(encoding="utf-8")).fetchall()


def test_every_question_can_be_checked():
    questions = {str(int(path.name[:2])) for path in ANSWERS.glob("*.sql")}
    assert questions == set(json.loads(EXPECTED.read_text(encoding="utf-8")))


@pytest.mark.parametrize(
    ("rows", "hint"),
    [
        (RIGHT, "Correct"),
        ([(zone, float(trips)) for zone, trips in RIGHT], "Correct"),
        ([], "no rows"),
        ([row[:1] for row in RIGHT], "2 columns are needed, not 1"),
        (RIGHT[:2], "3 rows are needed, not 2"),
        (RIGHT[::-1], "only the order"),
        ([("JFK", 31), *RIGHT[1:]], "column 2."),
    ],
)
def test_the_checker_names_the_mistake(rows, hint):
    assert hint in compare(rows, describe(RIGHT))


def test_comments_alone_are_not_an_answer():
    assert not has_query("-- QUESTION 1\n\n-- a hint\n")
    assert has_query("-- QUESTION 1\nSELECT 1;")
