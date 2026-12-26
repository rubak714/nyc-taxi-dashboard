"""The documents have to match the data and each other."""

from experiments.results import README, update


def test_the_numbers_in_the_readme_are_up_to_date():
    text = README.read_text(encoding="utf-8")
    assert update(text) == text, "run: python -m experiments.results"
