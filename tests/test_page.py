"""Opens the real page without a browser and uses its filters."""

import pytest
from streamlit.testing.v1 import AppTest


@pytest.fixture
def page():
    page = AppTest.from_file("../app.py", default_timeout=30).run()
    assert not page.exception
    return page


def tile(page: AppTest, name: str) -> str:
    return next(m.value for m in page.metric if m.label.startswith(name))


def test_the_borough_filter_changes_the_numbers(page):
    before = tile(page, "Trips")
    page.selectbox[0].select("Queens").run()
    assert not page.exception
    assert tile(page, "Trips") != before


def test_no_weekday_gives_a_hint_instead_of_an_error(page):
    page.button_group[0].set_value([]).run()
    assert not page.exception
    assert "at least one weekday" in page.info[0].value


def test_a_single_month_has_no_month_comparison(page):
    page.select_slider[0].set_range("2025-03", "2025-03").run()
    assert not page.exception
    assert not any("month by month" in title.value for title in page.subheader)


@pytest.mark.parametrize("borough", ["Staten Island", "EWR"])
def test_a_quiet_borough_on_one_weekday_still_works(page, borough):
    page.selectbox[0].select(borough)
    page.button_group[0].set_value([2])
    page.select_slider[0].set_range("2025-01", "2025-01").run()
    assert not page.exception


def test_a_quiet_borough_is_not_rounded_to_whole_trips(page):
    page.selectbox[0].select("Staten Island").run()
    assert tile(page, "Trips per day") == "12.0"
