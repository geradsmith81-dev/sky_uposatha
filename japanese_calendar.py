"""
Japan's Buddhist year on the Gregorian calendar (since 1873 Japan has kept most temple festivals on the same
month and day of the Gregorian calendar), with the two Higan weeks fixed from the JPL equinoxes.

* Higan (higan-e): the seven days centred on the spring and autumn equinox days. The equinox day is the date
  in Japan Standard Time (UTC+9) of the instant the Sun reaches 0 or 180 degrees of apparent longitude,
  which is how the National Astronomical Observatory of Japan fixes Shunbun no hi and Shubun no hi.
* Obon: 13-16 July (Tokyo and parts of eastern Japan), 13-16 August (most of Japan) or 13-15 of the
  seventh month of the old lunar calendar (Okinawa); chosen in the settings.
* The Japanese era (gengo): Reiwa from 1 May 2019, Heisei from 8 Jan 1989, Showa from 25 Dec 1926,
  Taisho from 30 Jul 1912, Meiji before.
"""
from __future__ import annotations

from datetime import date, timedelta
from functools import lru_cache

import eastasian_calendar as ea
import sky_engine

ERAS = [(date(2019, 5, 1), "Reiwa", "令和"), (date(1989, 1, 8), "Heisei", "平成"), (date(1926, 12, 25), "Showa", "昭和"),
        (date(1912, 7, 30), "Taisho", "大正"), (date(1868, 10, 23), "Meiji", "明治")]
MONTHS_JA = {m: f"{m}月" for m in range(1, 13)}
WEEKDAYS_JA = ["月", "火", "水", "木", "金", "土", "日"]
OBON = {"august": "13-16 August (most of Japan)", "july": "13-16 July (Tokyo and parts of the east)",
        "lunar": "13-15 of the 7th lunar month (Okinawa)"}


def era(g: date) -> tuple[str, str, int]:
    for start, en, ja in ERAS:
        if g >= start:
            return en, ja, g.year - start.year + 1
    return "Meiji", "明治", g.year - 1867


@lru_cache(maxsize=1)
def equinox_days() -> dict:
    """{(year, 0 or 12): date} equinox day in Japan Standard Time (term 0 = spring, 12 = autumn)."""
    out = {}
    for t, k in sky_engine.event_pairs("term"):
        if k in (0, 12):
            out[(t.year, k)] = ea.local_date("japan", t)
    return out


def higan(year: int, spring: bool) -> tuple[date, date, date] | None:
    """(first day, middle day = equinox day, last day) of the Higan week."""
    d = equinox_days().get((year, 0 if spring else 12))
    if d is None:
        return None
    return d - timedelta(days=3), d, d + timedelta(days=3)


class JapaneseCalendar:
    """Gregorian months, with the era year and the old lunar date for reference."""
    calendar = "japanese"

    def __init__(self, obon: str = "august"):
        self.obon = obon
        self.first_day, self.last_day = date(1873, 1, 1), date(2149, 12, 31)

    def covers(self, g: date) -> bool:
        return self.first_day <= g <= self.last_day

    def month_of(self, g: date) -> dict:
        s = g.replace(day=1)
        n = ((s.replace(year=s.year + 1, month=1) if s.month == 12 else s.replace(month=s.month + 1)) - s).days
        return {"year": g.year, "month": g.month, "leap": False, "start": s, "length": n,
                "days": [(s + timedelta(days=k), k + 1, False) for k in range(n)]}

    def year_months(self, y: int) -> list[dict]:
        return [self.month_of(date(y, m, 1)) for m in range(1, 13)]
