"""Parse the date expressions that turn up in real text.

Handles relative offsets ("in 3 days", "2 weeks ago"), weekday names ("next monday"), month names
("March 4 2026", "4 Mar 2026"), ISO dates with an optional time, and slash dates whose day/month
order is decided by the caller. Anything it cannot read raises DateParseError instead of guessing.
"""
from __future__ import annotations

import re
from datetime import date, datetime, timedelta

_MONTHS = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
    "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9, "oct": 10,
    "october": 10, "nov": 11, "november": 11, "dec": 12, "december": 12,
}

_WEEKDAYS = {
    "mon": 0, "monday": 0, "tue": 1, "tues": 1, "tuesday": 1,
    "wed": 2, "weds": 2, "wednesday": 2, "thu": 3, "thur": 3, "thurs": 3, "thursday": 3,
    "fri": 4, "friday": 4, "sat": 5, "saturday": 5, "sun": 6, "sunday": 6,
}

_ISO = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})(?:[T ](\d{1,2}):(\d{2})(?::(\d{2}))?)?$")
_SLASH = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})$")
_MONTH_FIRST = re.compile(r"^([A-Za-z]+)\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})$")
_DAY_FIRST = re.compile(r"^(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]+)\.?,?\s+(\d{4})$")
_OFFSET = re.compile(r"^(in\s+)?(\d+)\s+(minute|hour|day|week|month|year)s?(\s+ago)?$")
_WEEKDAY_REL = re.compile(r"^(next|last|this)\s+([A-Za-z]+)$")

_DAY_UNITS = {"minute": 1 / 1440, "hour": 1 / 24, "day": 1, "week": 7}


class DateParseError(ValueError):
    pass


def _add_months(moment: datetime, months: int) -> datetime:
    """Shift by whole months, clamping the day to the target month's length."""
    total = moment.month - 1 + months
    year = moment.year + total // 12
    month = total % 12 + 1
    day = min(moment.day, _days_in_month(year, month))
    return moment.replace(year=year, month=month, day=day)


def _days_in_month(year: int, month: int) -> int:
    if month == 12:
        following = date(year + 1, 1, 1)
    else:
        following = date(year, month + 1, 1)
    return (following - date(year, month, 1)).days


def _build(year: int, month: int, day: int, hour: int = 0, minute: int = 0, second: int = 0) -> datetime:
    try:
        return datetime(year, month, day, hour, minute, second)
    except ValueError as exc:
        raise DateParseError(f"{year:04d}-{month:02d}-{day:02d} is not a real date: {exc}") from None


def parse_date(text: str, now: datetime | None = None, dayfirst: bool = False) -> datetime:
    """Return the datetime that `text` names, measured from `now` (default: the current time).

    dayfirst only affects slash dates such as 04/03/2026.
    """
    if not isinstance(text, str):
        raise TypeError("date expression must be a string")
    raw = re.sub(r"\s+", " ", text.strip())
    if not raw:
        raise DateParseError("empty date expression")
    lowered = raw.lower()

    base = now if now is not None else datetime.now()
    if not isinstance(base, datetime):
        base = datetime(base.year, base.month, base.day)

    if lowered in ("now", "right now"):
        return base
    if lowered == "today":
        return base.replace(hour=0, minute=0, second=0, microsecond=0)
    if lowered == "tomorrow":
        return base.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    if lowered == "yesterday":
        return base.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=1)

    match = _OFFSET.match(lowered)
    if match:
        prefix, count_text, unit, ago = match.groups()
        count = int(count_text)
        sign = -1 if ago else 1
        if prefix and ago:
            raise DateParseError(f"ambiguous direction in {raw!r}: both 'in' and 'ago'")
        if unit in _DAY_UNITS:
            shift = timedelta(days=_DAY_UNITS[unit] * count) * sign
            return base + shift
        months = count * 12 if unit == "year" else count
        return _add_months(base, months * sign)

    match = _WEEKDAY_REL.match(lowered)
    if match:
        relation, name = match.groups()
        if name not in _WEEKDAYS:
            raise DateParseError(f"unknown weekday {name!r}")
        target = _WEEKDAYS[name]
        midnight = base.replace(hour=0, minute=0, second=0, microsecond=0)
        if relation == "next":
            delta = (target - base.weekday()) % 7 or 7
        elif relation == "last":
            delta = -((base.weekday() - target) % 7 or 7)
        else:
            delta = target - base.weekday()
        return midnight + timedelta(days=delta)

    match = _ISO.match(raw)
    if match:
        year, month, day, hour, minute, second = match.groups()
        return _build(int(year), int(month), int(day),
                      int(hour or 0), int(minute or 0), int(second or 0))

    match = _SLASH.match(raw)
    if match:
        first, second, year = (int(part) for part in match.groups())
        if first > 12 and second <= 12:
            day, month = first, second            # only one order is a real date
        elif second > 12 and first <= 12:
            day, month = second, first
        elif dayfirst:
            day, month = first, second
        else:
            day, month = second, first
        return _build(year, month, day)

    match = _MONTH_FIRST.match(raw)
    if match:
        name, day, year = match.groups()
        month = _MONTHS.get(name.lower())
        if month is None:
            raise DateParseError(f"unknown month {name!r}")
        return _build(int(year), month, int(day))

    match = _DAY_FIRST.match(raw)
    if match:
        day, name, year = match.groups()
        month = _MONTHS.get(name.lower())
        if month is None:
            raise DateParseError(f"unknown month {name!r}")
        return _build(int(year), month, int(day))

    raise DateParseError(f"cannot read a date from {text!r}")


def to_iso(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%S")
