# date-parser-lite

Parse the date expressions that turn up in text: relative offsets, weekday names, month names, ISO dates and slash dates. Everything is measured from a `now` you pass in, which makes the results testable, and anything unreadable raises `DateParseError` instead of returning a nearby guess.

## Layout

```
datelite/parser.py     parse_date, to_iso, DateParseError
tests/test_parser.py   11 tests
demo.py                the run below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
reference now: 2026-03-04T15:30:00 (weekday Wednesday)

expression             parsed               days from now
today                  2026-03-04T00:00:00          -0.65
tomorrow               2026-03-05T00:00:00          +0.35
yesterday              2026-03-03T00:00:00          -1.65
in 3 days              2026-03-07T15:30:00          +3.00
2 weeks                2026-03-18T15:30:00         +14.00
in 1 hour              2026-03-04T16:30:00          +0.04
45 minutes             2026-03-04T16:15:00          +0.03
3 days ago             2026-03-01T15:30:00          -3.00
1 year ago             2025-03-04T15:30:00        -365.00
in 1 month             2026-04-04T15:30:00         +31.00
next monday            2026-03-09T00:00:00          +4.35
last friday            2026-02-27T00:00:00          -5.65
this monday            2026-03-02T00:00:00          -2.65
2026-12-24             2026-12-24T00:00:00        +294.35
2026-12-24T18:00       2026-12-24T18:00:00        +295.10
24/12/2026             2026-12-24T00:00:00        +294.35
December 24 2026       2026-12-24T00:00:00        +294.35
24 Dec 2026            2026-12-24T00:00:00        +294.35
Dec 24, 2026           2026-12-24T00:00:00        +294.35

2026-02-30             rejected: 2026-02-30 is not a real date: day is out of range for month
31/02/2026             rejected: 2026-02-31 is not a real date: day is out of range for month
next caturday          rejected: unknown weekday 'caturday'
in 3 days ago          rejected: ambiguous direction in 'in 3 days ago': both 'in' and 'ago'
someday                rejected: cannot read a date from 'someday'
```

`python -m pytest -q`:

```
...........                                                              [100%]
11 passed in 0.01s
```

## What the numbers say

- 19 of 19 expressions parsed against a fixed reference of Wednesday 2026-03-04 15:30, including offsets in both directions, three weekday relations and four written date formats.
- Month arithmetic clamps instead of overflowing: 31 January plus one month is 28 February, plus two months is 31 March.
- Five malformed inputs are rejected, each with a reason: an impossible date, an impossible month, an unknown weekday, a contradiction (`in 3 days ago`), and plain text.
- Slash dates default to month-first, but a component above 12 settles the order on its own, so `24/12/2026` is 24 December either way.

## Limits

- English only, and only the forms in the table above. No times of day like `3pm`, no combinations like `1 day and 3 hours`, no time zones.
- `next monday` is always strictly in the future (a week away when today is Monday); `this monday` is the Monday of the current week and can be in the past.
- The day a bare relative offset keeps the reference clock time: `in 3 days` is three days later at the same hour, while `tomorrow` is midnight.
- Month and year offsets are calendar arithmetic, not fixed day counts, so `1 year ago` across a leap day lands on the same date, not 365 days back.
- It does not read a date out of a longer sentence; the whole string has to be the expression.
