from datetime import datetime

import pytest

from datelite import DateParseError, parse_date, to_iso

NOW = datetime(2026, 3, 4, 15, 30, 0)   # a Wednesday


def test_iso_dates_with_and_without_time():
    assert parse_date("2026-03-04", NOW) == datetime(2026, 3, 4)
    assert parse_date("2026-03-04T08:05:09", NOW) == datetime(2026, 3, 4, 8, 5, 9)
    assert parse_date("2026-03-04 08:05", NOW) == datetime(2026, 3, 4, 8, 5)


def test_slash_dates_respect_dayfirst():
    assert parse_date("04/03/2026", NOW) == datetime(2026, 4, 3)                      # month/day
    assert parse_date("04/03/2026", NOW, dayfirst=True) == datetime(2026, 3, 4)       # day/month
    assert parse_date("24/12/2026", NOW) == datetime(2026, 12, 24)                    # 24 cannot be a month


def test_month_names_both_orders():
    assert parse_date("March 4 2026", NOW) == datetime(2026, 3, 4)
    assert parse_date("Mar 4, 2026", NOW) == datetime(2026, 3, 4)
    assert parse_date("4 March 2026", NOW) == datetime(2026, 3, 4)
    assert parse_date("4th of March 2026".replace(" of", ""), NOW) == datetime(2026, 3, 4)


def test_relative_offsets_forward():
    assert parse_date("in 3 days", NOW) == datetime(2026, 3, 7, 15, 30)
    assert parse_date("2 weeks", NOW) == datetime(2026, 3, 18, 15, 30)
    assert parse_date("in 1 hour", NOW) == datetime(2026, 3, 4, 16, 30)


def test_relative_offsets_backward():
    assert parse_date("3 days ago", NOW) == datetime(2026, 3, 1, 15, 30)
    assert parse_date("1 year ago", NOW) == datetime(2025, 3, 4, 15, 30)


def test_month_offsets_clamp_to_month_end():
    jan31 = datetime(2026, 1, 31, 9, 0)
    assert parse_date("in 1 month", jan31) == datetime(2026, 2, 28, 9, 0)
    assert parse_date("in 2 months", jan31) == datetime(2026, 3, 31, 9, 0)


def test_today_tomorrow_yesterday_drop_the_clock():
    assert parse_date("today", NOW) == datetime(2026, 3, 4)
    assert parse_date("tomorrow", NOW) == datetime(2026, 3, 5)
    assert parse_date("yesterday", NOW) == datetime(2026, 3, 3)


def test_weekday_relations():
    assert parse_date("next monday", NOW) == datetime(2026, 3, 9)
    assert parse_date("last friday", NOW) == datetime(2026, 2, 27)
    assert parse_date("this monday", NOW) == datetime(2026, 3, 2)
    assert parse_date("next wednesday", NOW) == datetime(2026, 3, 11)   # never today


def test_errors():
    for bad in ("", "   ", "someday", "2026-02-30", "31/02/2026", "March 40 2026",
                "in 3 days ago", "next caturday", "2026-13-01", "March 4", "13/14/2026"):
        with pytest.raises(DateParseError):
            parse_date(bad, NOW)
    with pytest.raises(TypeError):
        parse_date(None, NOW)


def test_to_iso_round_trip():
    moment = parse_date("in 2 days", NOW)
    assert to_iso(moment) == "2026-03-06T15:30:00"
    assert parse_date(to_iso(moment), NOW) == moment


def test_now_defaults_to_the_clock():
    parsed = parse_date("today")
    assert parsed.hour == 0 and parsed.minute == 0
