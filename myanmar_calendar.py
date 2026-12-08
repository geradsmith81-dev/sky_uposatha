"""
The Myanmar (Burmese) lunisolar calendar, arithmetic.

A Python port of the core of Yan Naing Aye's ceMmDateTime.js (https://github.com/yan9a/mmcal, MIT licence,
copyright (c) 2018 Yan Naing Aye; see THIRD_PARTY.md), which reconstructs the calendar of the Myanmar
kings (Makaranta and Thandeikta systems), the British-era rules and the post-independence (1312 ME and
later) rules, with the published exceptions. Ported functions: GetMyConst, cal_watat, cal_my, j2m, m2j,
cal_mml, cal_mp, cal_sabbath and the Thingyan (new year) times. The port is checked day by day against
the JavaScript original for 1850-2150 (tools/validate.py).

Months: Tagu 1, Kason 2, Nayon 3, First Waso 0 (watat years only), (Second) Waso 4, Wagaung 5,
Tawthalin 6, Thadingyut 7, Tazaungmon 8, Nadaw 9, Pyatho 10, Tabodwe 11, Tabaung 12, Late Tagu 13,
Late Kason 14. Year types: 0 common, 1 little watat (extra month), 2 big watat (extra month and day).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date
from functools import lru_cache

JD_ORDINAL = 1721425
SY = 1577917828.0 / 4320000.0        # solar year (365.2587565 days)
LM = 1577917828.0 / 53433336.0       # lunar month (29.53058795 days)
MO = 1954168.050623                  # beginning of 0 ME (Myanmar time)

MONTHS = {0: ("First Waso", "ပဝါဆို"), 1: ("Tagu", "တန်ခူး"), 2: ("Kason", "ကဆုန်"), 3: ("Nayon", "နယုန်"),
          4: ("Waso", "ဝါဆို"), 5: ("Wagaung", "ဝါခေါင်"), 6: ("Tawthalin", "တော်သလင်း"),
          7: ("Thadingyut", "သီတင်းကျွတ်"), 8: ("Tazaungmon", "တန်ဆောင်မုန်း"), 9: ("Nadaw", "နတ်တော်"),
          10: ("Pyatho", "ပြာသို"), 11: ("Tabodwe", "တပို့တွဲ"), 12: ("Tabaung", "တပေါင်း"),
          13: ("Late Tagu", "နှောင်းတန်ခူး"), 14: ("Late Kason", "နှောင်းကဆုန်")}
SECOND_WASO = ("Second Waso", "ဒုတိယဝါဆို")
PHASES = {0: ("waxing", "လဆန်း"), 1: ("full moon", "လပြည့်"), 2: ("waning", "လဆုတ်"), 3: ("new moon", "လကွယ်")}
YEAR_TYPES = {0: "common year", 1: "little watat (extra month)", 2: "big watat (extra month and day)"}


def _search2(k, a):
    for i, row in enumerate(a):
        if row[0] == k:
            return i
    return -1


def get_my_const(my: int) -> dict:
    """Constants of the calendar era that year `my` (ME) belongs to."""
    ew = 0
    if my >= 1312:
        ei, wo, nm = 3, -0.5, 8
        fme, wte = [[1377, 1]], [1344, 1345]
    elif my >= 1217:
        ei, wo, nm = 2, -1, 4
        fme, wte = [[1234, 1], [1261, -1]], [1263, 1264]
    elif my >= 1100:
        ei, wo, nm = 1.3, -0.85, -1
        fme, wte = [[1120, 1], [1126, -1], [1150, 1], [1172, -1], [1207, 1]], [1201, 1202]
    elif my >= 798:
        ei, wo, nm = 1.2, -1.1, -1
        fme = [[813, -1], [849, -1], [851, -1], [854, -1], [927, -1], [933, -1], [936, -1], [938, -1],
               [949, -1], [952, -1], [963, -1], [968, -1], [1039, -1]]
        wte = []
    else:
        ei, wo, nm = 1.1, -1.1, -1
        fme = [[205, 1], [246, 1], [471, 1], [572, -1], [651, 1], [653, 2], [656, 1], [672, 1], [729, 1],
               [767, -1]]
        wte = []
    i = _search2(my, fme)
    if i >= 0:
        wo += fme[i][1]
    if my in wte:
        ew = 1
    return {"EI": ei, "WO": wo, "NM": nm, "EW": ew}


def _js_round(x: float) -> int:
    """JavaScript Math.round (halves round up)."""
    return math.floor(x + 0.5)


@lru_cache(maxsize=4096)
def cal_watat(my: int) -> tuple[int, int]:
    """(watat, fm): watat 1 if the year has an intercalary month; fm = JDN of the full moon of (2nd) Waso."""
    c = get_my_const(my)
    ta = (SY / 12 - LM) * (12 - c["NM"])
    ed = (SY * (my + 3739)) % LM
    if ed < ta:
        ed += LM
    fm = _js_round(SY * my + MO - ed + 4.5 * LM + c["WO"])
    if c["EI"] >= 2:
        tw = LM - (SY / 12 - LM) * c["NM"]
        watat = 1 if ed >= tw else 0
    else:
        watat = (my * 7 + 2) % 19
        watat = watat // 12
    watat ^= c["EW"]
    return watat, fm


@lru_cache(maxsize=4096)
def cal_my(my: int) -> tuple[int, int, int, int]:
    """(myt, tg1, fm, werr): year type, JDN of 1 Tagu, full moon of Waso, watat discrepancy flag."""
    yd = 0
    werr = 0
    watat2, fm2 = cal_watat(my)
    myt = watat2
    while True:
        yd += 1
        w1, fm1 = cal_watat(my - yd)
        if not (w1 == 0 and yd < 3):
            break
    if myt:
        nd = (fm2 - fm1) % 354
        myt = nd // 31 + 1
        fm = fm2
        if nd not in (30, 31):
            werr = 1
    else:
        fm = fm1 + 354 * yd
    tg1 = fm1 + 354 * yd - 102
    return myt, tg1, fm, werr


def cal_mml(mm: int, myt: int) -> int:
    mml = 30 - (mm % 2)
    if mm == 3:
        mml += myt // 2
    return mml


def cal_myl(myt: int) -> int:
    return 354 + (1 - 1 // (myt + 1)) * 30 + myt // 2


def cal_mp(md: int, mm: int, myt: int) -> int:
    """Moon phase: 0 waxing, 1 full moon, 2 waning, 3 new moon."""
    mml = cal_mml(mm, myt)
    return (md + 1) // 16 + md // 16 + md // mml


def cal_mf(md: int) -> int:
    """Fortnight day 1..15."""
    return md - 15 * (md // 16)


def cal_sabbath(md: int, mm: int, myt: int) -> int:
    """1 = sabbath (uposatha), 2 = sabbath eve, 0 = neither."""
    mml = cal_mml(mm, myt)
    if md in (8, 15, 23) or md == mml:
        return 1
    if md in (7, 14, 22) or md == mml - 1:
        return 2
    return 0


@dataclass(frozen=True)
class MDate:
    my: int            # Myanmar year (ME)
    mm: int            # month code (see module docstring)
    md: int            # day of the month 1..30
    myt: int           # year type

    @property
    def phase(self) -> int:
        return cal_mp(self.md, self.mm, self.myt)

    @property
    def fortnight_day(self) -> int:
        return cal_mf(self.md)

    @property
    def month_name(self) -> tuple[str, str]:
        if self.mm == 4 and self.myt:
            return SECOND_WASO
        return MONTHS[self.mm]

    @property
    def sasana_year(self) -> int:
        return self.my + 1182

    def __str__(self):
        ph = self.phase
        if ph in (1, 3):
            return f"{self.month_name[0]} {PHASES[ph][0]}, {self.my} ME"
        return f"{self.month_name[0]} {PHASES[ph][0]} {self.fortnight_day}, {self.my} ME"


def j2m(jdn: int) -> MDate:
    my = math.floor((jdn - 0.5 - MO) / SY)
    myt, tg1, _, _ = cal_my(my)
    dd = jdn - tg1 + 1
    b = myt // 2
    c = 1 // (myt + 1)
    myl = 354 + (1 - c) * 30 + b
    mmt = (dd - 1) // myl
    dd -= mmt * myl
    a = (dd + 423) // 512
    mm = math.floor((dd - b * a + c * a * 30 + 29.26) / 29.544)
    e = (mm + 12) // 16
    f = (mm + 11) // 16
    md = dd - math.floor(29.544 * mm - 29.26) - b * e + c * f * 30
    mm += f * 3 - e * 4 + 12 * mmt
    return MDate(my, mm, md, myt)


def m2j(my: int, mm: int, md: int) -> int:
    myt, tg1, _, _ = cal_my(my)
    mmt = mm // 13
    mm = (mm % 13) + mmt
    b = myt // 2
    c = 1 - (myt + 1) // 2
    mm += 4 - ((mm + 15) // 16) * 4 + (mm + 12) // 16
    dd = md + math.floor(29.544 * mm - 29.26) - c * ((mm + 11) // 16) * 30 + b * ((mm + 12) // 16)
    myl = 354 + (1 - c) * 30 + b
    dd += mmt * myl
    return dd + tg1 - 1


def thingyan(my: int) -> dict:
    """Thingyan (water festival) of the new year my: JDNs of akyo, akya, akyat days, atat, and New Year's Day."""
    ja = SY * my + MO
    jk = ja - (2.169918982 if my >= 1312 else 2.1675)
    akn, atn = _js_round(jk), _js_round(ja)
    return {"akyo": akn - 1, "akya": akn, "akyat": list(range(akn + 1, atn)), "atat": atn, "new_year": atn + 1}


def to_date(jdn: int) -> date:
    return date.fromordinal(jdn - JD_ORDINAL)


def to_jdn(g: date) -> int:
    return g.toordinal() + JD_ORDINAL


class MyanmarCalendar:
    calendar = "myanmar"

    def __init__(self, span=(date(1850, 1, 1), date(2150, 12, 31))):
        self.first_day, self.last_day = span

    def covers(self, g: date) -> bool:
        return self.first_day <= g <= self.last_day

    def from_gregorian(self, g: date) -> MDate:
        return j2m(to_jdn(g))

    def month_of(self, g: date) -> dict:
        m = self.from_gregorian(g)
        start = g.toordinal() - (m.md - 1)
        length = cal_mml(m.mm, m.myt)
        return {"year": m.my, "month": m.mm, "leap": m.mm == 0, "myt": m.myt,
                "start": date.fromordinal(start), "length": length,
                "days": [(date.fromordinal(start + k), k + 1, False) for k in range(length)]}

    def year_months(self, my: int) -> list[dict]:
        """The months of year my in order (from 1 Tagu to the day before the next 1 Tagu)."""
        myt, tg1, _, _ = cal_my(my)
        end = cal_my(my + 1)[1]
        out, j = [], tg1
        while j < end:
            rec = self.month_of(to_date(j))
            out.append(rec)
            j = rec["start"].toordinal() + JD_ORDINAL + rec["length"]
        return out

    def observed(self, my: int, mm: int, md: int) -> date:
        return to_date(m2j(my, mm, md))

    def full_moon(self, my: int, mm: int) -> date:
        myt = cal_my(my)[0]
        return to_date(m2j(my, mm, 15))

    def new_moon(self, my: int, mm: int) -> date:
        myt = cal_my(my)[0]
        return to_date(m2j(my, mm, cal_mml(mm, myt)))
