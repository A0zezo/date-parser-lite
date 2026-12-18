"""Parse a batch of date strings against one fixed reference time."""
from datetime import datetime

from datelite import DateParseError, parse_date, to_iso

now = datetime(2026, 3, 4, 15, 30)          # Wednesday
expressions = [
    "today", "tomorrow", "yesterday",
    "in 3 days", "2 weeks", "in 1 hour", "45 minutes",
    "3 days ago", "1 year ago", "in 1 month",
    "next monday", "last friday", "this monday",
    "2026-12-24", "2026-12-24T18:00", "24/12/2026",
    "December 24 2026", "24 Dec 2026", "Dec 24, 2026",
]

print(f"reference now: {to_iso(now)} (weekday {now.strftime('%A')})")
print()
print(f"{'expression':22} {'parsed':20} {'days from now':>13}")
for text in expressions:
    try:
        moment = parse_date(text, now)
        delta = (moment - now).total_seconds() / 86400
        print(f"{text:22} {to_iso(moment):20} {delta:+13.2f}")
    except DateParseError as exc:
        print(f"{text:22} error: {exc}")

print()
bad = ["2026-02-30", "31/02/2026", "next caturday", "in 3 days ago", "someday"]
for text in bad:
    try:
        parse_date(text, now)
        print(f"{text:22} parsed (unexpected)")
    except DateParseError as exc:
        print(f"{text:22} rejected: {exc}")
