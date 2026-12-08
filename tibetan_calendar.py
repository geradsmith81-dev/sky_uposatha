"""
The Tibetan (Kalacakra) calendar, Phugpa and Tsurphu versions.

Arithmetic, as computed by the almanac-makers: no ephemeris is used. The formulas are those of
S. Janson, "Tibetan calendar mathematics" (Uppsala, 2007; arXiv:1401.6285), sections 5-8 and appendix A.2:

* months: true month count n from (year Y, month M, leap flag) by the intercalation index;
  Phugpa (epoch E806) inserts a leap month when the index is 48 or 49, Tsurphu (epoch E1852) when it is
  0 or 1. A leap month precedes the regular month of the same number.
* days: true_date(d, n) = mean date + moon equation/60 - sun equation/60 is the (local Julian) date at
  the end of lunar day d; a calendar day takes the number of the lunar day that ends in it. If two end
  in it, the second number is skipped; if none ends in it, it takes the number of the next day, and the
  first of the two equal numbers is the leap ("extra") day.

Validated against Janson's Table 1 (Phugpa Losar 1927-2046), Table 7 (leap months 2000-2020), Table 8
(repeated and skipped days of 2012) and Table 9 (Phugpa and Tsurphu Losar 2000-2030): tools/validate.py.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction as F
from functools import lru_cache

JD_ORDINAL = 1721425           # date.fromordinal(JD - JD_ORDINAL) is the civil day with Julian day number JD

M1 = F(167025, 5656)           # mean synodic month, days
M2 = F(11135, 11312)           # mean lunar day (= M1/30)
S1 = F(65, 804)                # mean sun per month (fraction of a circle)
S2 = F(13, 4824)
A1 = F(253, 3528)              # moon's anomaly per month
A2 = F(1, 28)                  # per lunar day (the almanacs' rounded value, Janson remark 14)

VERSIONS = {
    # Phugpa (Phuglugs), the Dalai Lama's and Men-Tsee-Khang's calendar; epoch E806
    "phugpa": {"Y0": 806, "beta_star": 61, "beta": 123, "m0": 2015501 + F(4783, 5656),
               "s0": F(743, 804), "a0": F(475, 3528), "leap_ix": (48, 49)},
    # Tsurphu (Tsurluk), the Karma Kagyu calendar (Rumtek, Tsurphu); epoch E1852
    "tsurphu": {"Y0": 1852, "beta_star": 14, "beta": 187, "m0": 2397598 + F(1197103, 7635600),
                "s0": F(23, 27135), "a0": F(1, 49), "leap_ix": (0, 1)},
}
NAME = {"phugpa": "Phugpa", "tsurphu": "Tsurphu"}

# Tibetan month names (Phugpa: month 1 = mchu, month 3 = nag pa) and the Mongolian/Chinese animal months
MONTHS_SKT = {1: "Magha", 2: "Phalguna", 3: "Caitra", 4: "Vaisakha", 5: "Jyestha", 6: "Asadha",
              7: "Sravana", 8: "Bhadrapada", 9: "Asvina", 10: "Karttika", 11: "Margasirsa", 12: "Pausa"}
MONTHS_BO = {1: ("mchu zla ba", "མཆུ་ཟླ་བ།"), 2: ("dbo zla ba", "དབོ་ཟླ་བ།"), 3: ("nag pa zla ba", "ནག་པ་ཟླ་བ།"),
             4: ("sa ga zla ba", "ས་ག་ཟླ་བ།"), 5: ("snron zla ba", "སྣྲོན་ཟླ་བ།"), 6: ("chu stod zla ba", "ཆུ་སྟོད་ཟླ་བ།"),
             7: ("gro bzhin zla ba", "གྲོ་བཞིན་ཟླ་བ།"), 8: ("khrums zla ba", "ཁྲུམས་ཟླ་བ།"),
             9: ("tha skar zla ba", "ཐ་སྐར་ཟླ་བ།"), 10: ("smin drug zla ba", "སྨིན་དྲུག་ཟླ་བ།"),
             11: ("mgo zla ba", "མགོ་ཟླ་བ།"), 12: ("rgyal zla ba", "རྒྱལ་ཟླ་བ།")}
ELEMENTS = [("Wood", "ཤིང"), ("Fire", "མེ"), ("Earth", "ས"), ("Iron", "ལྕགས"), ("Water", "ཆུ")]
ANIMALS = [("Mouse", "བྱི་བ"), ("Ox", "གླང"), ("Tiger", "སྟག"), ("Rabbit", "ཡོས"), ("Dragon", "འབྲུག"),
           ("Snake", "སྦྲུལ"), ("Horse", "རྟ"), ("Sheep", "ལུག"), ("Monkey", "སྤྲེལ"), ("Bird", "བྱ"),
           ("Dog", "ཁྱི"), ("Pig", "ཕག")]
WEEKDAYS_BO = ["gza' spen pa", "gza' nyi ma", "gza' zla ba", "gza' mig dmar", "gza' lhag pa", "gza' phur bu",
               "gza' pa sangs"]   # Saturday .. Friday, Janson Table 5


def _amod(x, m):
    r = x % m
    return r if r else m


def _moon_tab(i: F) -> F:
    t = [0, 5, 10, 15, 19, 22, 24, 25]
    i = i % 28
    sign = 1
    if i >= 14:
        i -= 14
        sign = -1
    if i > 7:
        i = 14 - i
    lo = math.floor(i)
    frac = i - lo
    v = t[lo] if frac == 0 else t[lo] + (t[lo + 1] - t[lo]) * frac
    return sign * F(v)


def _sun_tab(i: F) -> F:
    t = [0, 6, 10, 11]
    i = i % 12
    sign = 1
    if i >= 6:
        i -= 6
        sign = -1
    if i > 3:
        i = 6 - i
    lo = math.floor(i)
    frac = i - lo
    v = t[lo] if frac == 0 else t[lo] + (t[lo + 1] - t[lo]) * frac
    return sign * F(v)


@dataclass(frozen=True)
class TDate:
    year: int                  # Tibetan year, numbered by the Gregorian year in which it begins
    month: int                 # 1..12
    leap_month: bool
    day: int                   # 1..30
    leap_day: bool             # the first of two days with the same number ("extra" day)
    n: int                     # true month count

    @property
    def rabjung_year(self) -> int:
        """Royal (Kalacakra) year count used in Tibet: Gregorian year + 127."""
        return self.year + 127

    def __str__(self):
        return (f"{self.day}{' (extra)' if self.leap_day else ''} {'leap ' if self.leap_month else ''}"
                f"month {self.month}, {year_name(self.year)[0]}")


def year_name(y: int) -> tuple[str, str]:
    """Element-animal name of the Tibetan year that begins in Gregorian year y (1984 = Wood-Mouse)."""
    k = (y - 1984) % 60
    el, el_bo = ELEMENTS[(k // 2) % 5]
    an, an_bo = ANIMALS[k % 12]
    return f"{el}-{an}", f"{el_bo}་{an_bo}"


class TibetanCalendar:
    """One version of the Tibetan calendar (phugpa or tsurphu)."""

    calendar = "tibetan"

    def __init__(self, version: str = "phugpa", span=(date(1850, 1, 1), date(2150, 12, 31))):
        if version not in VERSIONS:
            raise ValueError(version)
        self.version = version
        self.p = VERSIONS[version]
        self.first_day, self.last_day = span
        self._n_cache: dict[int, int] = {}

    # ---------------------------------------------------------------------------------------- months
    def true_month(self, Y: int, M: int, leap: bool) -> int:
        """True month count n of month M (leap or not) in year Y (Janson 5.10; A.9 for Tsurphu)."""
        p = self.p
        ms = 12 * (Y - p["Y0"]) + M - 3
        if self.version == "phugpa":
            return (67 * ms + p["beta_star"] + 17) // 65 - int(leap)
        return (67 * ms + p["beta_star"]) // 65 - int(leap)

    def month_of_n(self, n: int) -> tuple[int, int, bool]:
        """(Y, M, leap) of true month count n (Janson 5.19-5.22)."""
        b = self.p["beta"]
        x = -((-(65 * n + b)) // 67)              # ceiling
        M = _amod(x, 12)
        Y = -((-x) // 12) - 1 + self.p["Y0"]
        leap = (65 * n + b) % 67 in (1, 2)
        return Y, M, leap

    def has_leap_month(self, Y: int, M: int) -> bool:
        return self.month_of_n(self.true_month(Y, M, True)) == (Y, M, True)

    def leap_month_of_year(self, Y: int) -> int | None:
        for M in range(1, 13):
            if self.has_leap_month(Y, M):
                return M
        return None

    # ---------------------------------------------------------------------------------------- days
    def true_date(self, d: int, n: int) -> F:
        p = self.p
        mean_date = n * M1 + d * M2 + p["m0"]
        mean_sun = n * S1 + d * S2 + p["s0"]
        anom_moon = (n * A1 + d * A2 + p["a0"]) % 1
        anom_sun = (mean_sun - F(1, 4)) % 1
        return mean_date + _moon_tab(28 * anom_moon) / 60 - _sun_tab(12 * anom_sun) / 60

    def jd_end(self, d: int, n: int) -> int:
        """Julian day number of the calendar day in which lunar day d of month n ends."""
        return math.floor(self.true_date(d, n))

    @lru_cache(maxsize=4096)
    def _month_days(self, n: int) -> tuple:
        """[(jd, day, leap_day)] for every calendar day of true month n, in order."""
        first = self.jd_end(30, n - 1) + 1
        last = self.jd_end(30, n)
        ends = [self.jd_end(d, n) for d in range(1, 31)]
        out = []
        for jd in range(first, last + 1):
            ending = [d for d, e in zip(range(1, 31), ends) if e == jd]
            if ending:
                out.append((jd, ending[0], False))
            else:   # no lunar day ends today: today repeats the number of the next lunar day (first = leap)
                nxt = next(d for d, e in zip(range(1, 31), ends) if e > jd)
                out.append((jd, nxt, True))
        return tuple(out)

    def _n_estimate(self, jd: int) -> int:
        return math.floor((jd - self.p["m0"]) / M1)

    def from_jd(self, jd: int) -> TDate:
        n = self._n_estimate(jd)
        for k in (n - 1, n, n + 1, n + 2):
            for j, d, lp in self._month_days(k):
                if j == jd:
                    Y, M, leap = self.month_of_n(k)
                    return TDate(Y, M, leap, d, lp, k)
        raise ValueError(jd)

    def from_gregorian(self, g: date) -> TDate:
        return self.from_jd(g.toordinal() + JD_ORDINAL)

    def to_gregorian(self, Y: int, M: int, day: int, leap_month: bool = False, leap_day: bool = False) -> date | None:
        """The civil date of a Tibetan date; None if that day number is skipped in that month."""
        n = self.true_month(Y, M, leap_month)
        if leap_month and self.month_of_n(n) != (Y, M, True):
            return None
        hits = [(j, lp) for j, d, lp in self._month_days(n) if d == day]
        if not hits:
            return None
        for j, lp in hits:
            if lp == leap_day:
                return date.fromordinal(j - JD_ORDINAL)
        return date.fromordinal(hits[-1][0] - JD_ORDINAL)

    def observed(self, Y: int, M: int, day: int) -> date:
        """The day an observance on lunar day `day` of regular month M is kept: if the number is skipped,
        the day before (the day carrying the preceding number); if it is repeated, the second (regular) day."""
        n = self.true_month(Y, M, False)
        days = self._month_days(n)
        regular = [j for j, d, lp in days if d == day and not lp]
        if regular:
            return date.fromordinal(regular[0] - JD_ORDINAL)
        before = [j for j, d, lp in days if d < day]
        j = before[-1] if before else days[0][0]
        return date.fromordinal(j - JD_ORDINAL)

    def losar(self, Y: int) -> date:
        """Tibetan New Year: the day after day 30 of regular month 12 of the previous year (Janson sec. 8)."""
        n = self.true_month(Y - 1, 12, False)
        return date.fromordinal(self.jd_end(30, n) + 1 - JD_ORDINAL)

    # ---------------------------------------------------------------------------------------- month lists (shared interface)
    def covers(self, g: date) -> bool:
        return self.first_day <= g <= self.last_day

    def month_of(self, g: date):
        t = self.from_gregorian(g)
        return self._month_record(t.n)

    def _month_record(self, n: int):
        Y, M, leap = self.month_of_n(n)
        days = self._month_days(n)
        return {"n": n, "year": Y, "month": M, "leap": leap,
                "start": date.fromordinal(days[0][0] - JD_ORDINAL), "length": len(days),
                "days": [(date.fromordinal(j - JD_ORDINAL), d, lp) for j, d, lp in days]}

    def year_months(self, Y: int) -> list[dict]:
        n0 = self.true_month(Y, 1, self.has_leap_month(Y, 1))
        n1 = self.true_month(Y, 12, False)
        return [self._month_record(n) for n in range(n0, n1 + 1)]
