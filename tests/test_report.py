import re

import pytest

from experiments.report import replace_block, table


def test_only_the_named_block_changes():
    text = "a\n<!-- x:start -->\nold\n<!-- x:end -->\nb\n<!-- y:start -->\nkeep\n<!-- y:end -->\n"
    assert replace_block(text, "x", "new") == text.replace("old", "new")


def test_a_missing_block_is_an_error_and_not_silently_skipped():
    with pytest.raises(ValueError, match="found 0"):
        replace_block("no block here", "x", "new")


def test_a_table_is_840_pixels_wide_and_keeps_its_links():
    html = table(["a", "b", "c"], [["**1**", "[two](x.md)", "`a < b`"]])
    assert sum(int(width) for width in re.findall(r'width="(\d+)"', html)) == 840
    assert "<td><b>1</b></td>" in html
    assert '<td><a href="x.md">two</a></td>' in html
    assert "<td><code>a &lt; b</code></td>" in html
