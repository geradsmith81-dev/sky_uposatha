"""
The Thai lunar calendar (patithin chanthrakhati), as kept for Buddhist holy days in Thailand, Laos and
Cambodia.

Arithmetic by year type, from the year-type tables of the `holidays` library (holidays/calendars/thai.py,
MIT licence, (c) Vacanza team; based on Ninenik Narkdee's PHP implementation and cross-checked with the
myhora.com Thai calendars for B.E. 2300-2700; see THIRD_PARTY.md):

* pakatimat (normal year): 12 months, 354 days; odd months 29 days, even months 30;
* athikawan (extra-day year): month 7 has 30 days (355 days);
* athikamat (extra-month year): a second month 8 ("8-8") of 30 days (384 days).

Each month has 15 waxing days; the waning half has 14 days in a 29-day month and 15 in a 30-day month.
Uposatha (wan phra) days are waxing 8 and 15, and waning 8 and the last day. The Khmer calendar of
Cambodia uses the same months, but keeps Magha, Visakha and Atthami Puja in months 3 and 6 even in an
athikamat year (Thailand and Laos move them to months 4 and 7).

Range: lunar years 1914-2157 (the year beginning in Nov/Dec of the previous Gregorian year).
"""
from __future__ import annotations

from datetime import date, timedelta
from functools import lru_cache

START_DATE = date(1913, 11, 28)   # 1st waxing of month 1 of lunar year 1914
START_YEAR, END_YEAR = 1914, 2157

ATHIKAWAN_YEARS = frozenset((
    1914, 1917, 1925, 1929, 1933, 1936, 1945, 1949, 1952, 1957, 1963, 1970, 1973, 1979,
    1987, 1990, 1997, 2000, 2006, 2009, 2016, 2020, 2025, 2032, 2035, 2041, 2046, 2052,
    2055, 2058, 2067, 2071, 2076, 2083, 2086, 2092, 2097, 2103, 2109, 2111, 2117, 2121,
    2126, 2133, 2136, 2142, 2147, 2153,
))
ATHIKAMAT_YEARS = frozenset((
    1915, 1918, 1920, 1923, 1926, 1928, 1931, 1934, 1937, 1939, 1942, 1944, 1947, 1950,
    1953, 1956, 1958, 1961, 1964, 1966, 1969, 1972, 1975, 1977, 1980, 1983, 1985, 1988,
    1991, 1993, 1996, 1999, 2002, 2004, 2007, 2010, 2012, 2015, 2018, 2021, 2023, 2026,
    2029, 2031, 2034, 2037, 2040, 2043, 2045, 2048, 2050, 2053, 2056, 2059, 2062, 2064,
    2066, 2069, 2072, 2074, 2077, 2080, 2082, 2085, 2088, 2091, 2094, 2096, 2099, 2101,
    2104, 2107, 2112, 2114, 2116, 2119, 2122, 2124, 2127, 2130, 2132, 2135, 2138, 2141,
    2144, 2146, 2149, 2151, 2154, 2157,
))

MONTHS = {1: ("Duean Ai", "เดือนอ้าย"), 2: ("Duean Yi", "เดือนยี่"), 3: ("Duean Sam", "เดือนสาม"),
          4: ("Duean Si", "เดือนสี่"), 5: ("Duean Ha", "เดือนห้า"), 6: ("Duean Hok", "เดือนหก"),
          7: ("Duean Chet", "เดือนเจ็ด"), 8: ("Duean Paet", "เดือนแปด"), 9: ("Duean Kao", "เดือนเก้า"),
          10: ("Duean Sip", "เดือนสิบ"), 11: ("Duean Sip-et", "เดือนสิบเอ็ด"), 12: ("Duean Sip-song", "เดือนสิบสอง")}
SECOND_EIGHTH = ("Duean Paet Lang", "เดือนแปดหลัง")
WAXING, WANING = ("waxing", "ขึ้น"), ("waning", "แรม")
YEAR_TYPES = {"pakatimat": ("normal year", "ปกติมาส"), "athikawan": ("extra-day year", "อธิกวาร"),
              "athikamat": ("extra-month year", "อธิกมาส")}


def year_type(y: int) -> str:
    if y in ATHIKAMAT_YEARS:
        return "athikamat"
    if y in ATHIKAWAN_YEARS:
        return "athikawan"
    return "pakatimat"


@lru_cache(maxsize=512)
def year_start(y: int) -> date | None:
    """1st waxing day of month 1 of lunar year y (it falls in Nov/Dec of y - 1)."""
    if not START_YEAR <= y <= END_YEAR + 1:
        return None
    days = 354 * (y - START_YEAR)
    for k in range(START_YEAR, y):
        days += 30 if k in ATHIKAMAT_YEARS else (1 if k in ATHIKAWAN_YEARS else 0)
    return START_DATE + timedelta(days=days)


def month_plan(y: int) -> list[tuple[int, bool, int]]:
    """[(month, second_eighth, length)] for lunar year y."""
    t = year_type(y)
    out = []
    for m in range(1, 13):
        n = 29 if m % 2 else 30
        if m == 7 and t == "athikawan":
            n = 30
        out.append((m, False, n))
        if m == 8 and t == "athikamat":
            out.append((8, True, 30))
    return out


class ThaiCalendar:
    calendar = "thai"

    def __init__(self, variant: str = "thai"):
        self.variant = variant               # "thai" (Thailand), "lao" (Laos) or "khmer" (Cambodia)
        self.first_day = year_start(START_YEAR)
        self.last_day = year_start(END_YEAR + 1) - timedelta(days=1)

    def covers(self, g: date) -> bool:
        return self.first_day <= g <= self.last_day

    def year_of(self, g: date) -> int:
        y = g.year + 1
        while year_start(y) > g:
            y -= 1
        return y

    def year_months(self, y: int) -> list[dict]:
        d = year_start(y)
        out = []
        for m, second, n in month_plan(y):
            out.append({"year": y, "month": m, "leap": second, "start": d, "length": n,
                        "days": [(d + timedelta(days=k), k + 1, False) for k in range(n)]})
            d += timedelta(days=n)
        return out

    def month_of(self, g: date) -> dict:
        for rec in self.year_months(self.year_of(g)):
            if rec["start"] <= g < rec["start"] + timedelta(days=rec["length"]):
                return rec
        raise ValueError(g)

    def from_gregorian(self, g: date) -> dict:
        rec = self.month_of(g)
        day = (g - rec["start"]).days + 1
        waxing = day <= 15
        return {"year": rec["year"], "month": rec["month"], "second_eighth": rec["leap"], "day": day,
                "waxing": waxing, "fortnight_day": day if waxing else day - 15, "length": rec["length"]}

    def observed(self, y: int, month: int, day: int, second: bool = False) -> date:
        """Day `day` (1..30, waning days counted from 16) of `month`; second=True for the second month 8."""
        for rec in self.year_months(y):
            if rec["month"] == month and rec["leap"] == second:
                return rec["start"] + timedelta(days=min(day, rec["length"]) - 1)
        raise ValueError((y, month))

    def holy_month(self, y: int, month: int) -> tuple[int, bool]:
        """The month in which a holy day nominally in `month` is kept in year y. In an athikamat year
        Thailand and Laos move Magha (3), Visakha and Atthami Puja (6) one month later, and Asalha Puja and
        the start of the rains (8) to the second month 8; Cambodia moves only the month-8 days."""
        if year_type(y) != "athikamat":
            return month, False
        if month == 8:
            return 8, True
        if month in (3, 6) and self.variant != "khmer":
            return month + 1, False
        return month, False

    def uposatha(self, rec: dict) -> list[tuple[date, str]]:
        """Wan phra days of a month: waxing 8, full moon (waxing 15), waning 8, last day (new moon)."""
        s, n = rec["start"], rec["length"]
        return [(s + timedelta(days=7), "waxing 8"), (s + timedelta(days=14), "full moon"),
                (s + timedelta(days=22), "waning 8"), (s + timedelta(days=n - 1), "new moon")]
