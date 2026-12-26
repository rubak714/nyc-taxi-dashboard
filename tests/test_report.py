import pytest

from experiments.report import replace_block, table


def test_only_the_named_block_changes():
    text = "a\n<!-- x:start -->\nold\n<!-- x:end -->\nb\n<!-- y:start -->\nkeep\n<!-- y:end -->\n"
    assert replace_block(text, "x", "new") == text.replace("old", "new")


def test_a_missing_block_is_an_error_and_not_silently_skipped():
    with pytest.raises(ValueError, match="found 0"):
        replace_block("no block here", "x", "new")


def test_numbers_are_aligned_to_the_right():
    assert table(["a", "b"], [["1", "2"]]) == "| a | b |\n|---|---:|\n| 1 | 2 |"
