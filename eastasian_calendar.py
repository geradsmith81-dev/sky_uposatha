"""
The East Asian lunisolar calendar (Chinese nongli, Korean eumnyeok, Vietnamese am lich, Japanese kyureki),
computed from NASA JPL DE440s by the modern rule (Chinese national standard GB/T 33661-2017):

* a month begins on the civil day, at the reference meridian, that contains the new moon;
* the 12 "major" solar terms (zhongqi) are the Sun's apparent longitude at multiples of 30 degrees;
  the month containing the winter solstice (270 degrees) is month 11;
* if 13 months begin between one month 11 and the next, the first of them with no major term is the
  leap month and takes the number of the month before it.

The meridians differ, and so occasionally do the dates:
  China     UTC+8 (120 deg E) from 1929; before that Beijing local mean time (116 deg 25' E)
  Korea     UTC+9 (135 deg E), but UTC+8:30 (127.5 deg E) from 1 Apr 1908 to 31 Dec 1911 and from
            21 Mar 1954 to 9 Aug 1961, and Seoul local mean time before 1908
  Vietnam   UTC+7 (105 deg E) from 1968; UTC+8 before (as in North Vietnam's 1967 decree)
  Japan     UTC+9 (135 deg E): the old calendar (kyureki), unofficial since 1873

The Qing dynasty's calendar (to 1911) used older rules, so in a few years before 1912 the dates printed
then can differ from this reconstruction; docs/VALIDATION.md lists the checks.
"""
from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache

import sky_engine

VARIANTS = {
    "china": "China", "korea": "Korea", "vietnam": "Vietnam", "japan": "Japan (old calendar)",
}
STEMS = [("Jia", "甲"), ("Yi", "乙"), ("Bing", "丙"), ("Ding", "丁"), ("Wu", "戊"),
         ("Ji", "己"), ("Geng", "庚"), ("Xin", "辛"), ("Ren", "壬"), ("Gui", "癸")]
BRANCHES = [("Zi", "子", "Rat"), ("Chou", "丑", "Ox"), ("Yin", "寅", "Tiger"), ("Mao", "卯", "Rabbit"),
            ("Chen", "辰", "Dragon"), ("Si", "巳", "Snake"), ("Wu", "午", "Horse"), ("Wei", "未", "Goat"),
            ("Shen", "申", "Monkey"), ("You", "酉", "Rooster"), ("Xu", "戌", "Dog"), ("Hai", "亥", "Pig")]
MONTH_ZH = {1: "正月", 2: "二月", 3: "三月", 4: "四月", 5: "五月", 6: "六月", 7: "七月", 8: "八月", 9: "九月",
            10: "十月", 11: "冬月", 12: "腊月"}
DAY_ZH = ["初一", "初二", "初三", "初四", "初五", "初六", "初七", "初八", "初九", "初十",
          "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九", "二十",
          "廿一", "廿二", "廿三", "廿四", "廿五", "廿六", "廿七", "廿八", "廿九", "三十"]
# the 24 solar terms, by tropical longitude 15k degrees (k = 0 is the spring equinox)
TERMS = [("Chunfen", "春分", "Spring equinox"), ("Qingming", "清明", "Clear and bright"),
         ("Guyu", "谷雨", "Grain rain"), ("Lixia", "立夏", "Start of summer"),
         ("Xiaoman", "小满", "Grain buds"), ("Mangzhong", "芒种", "Grain in ear"),
         ("Xiazhi", "夏至", "Summer solstice"), ("Xiaoshu", "小暑", "Minor heat"),
         ("Dashu", "大暑", "Major heat"), ("Liqiu", "立秋", "Start of autumn"),
         ("Chushu", "处暑", "End of heat"), ("Bailu", "白露", "White dew"),
         ("Qiufen", "秋分", "Autumn equinox"), ("Hanlu", "寒露", "Cold dew"),
         ("Shuangjiang", "霜降", "Frost's descent"), ("Lidong", "立冬", "Start of winter"),
         ("Xiaoxue", "小雪", "Minor snow"), ("Daxue", "大雪", "Major snow"),
         ("Dongzhi", "冬至", "Winter solstice"), ("Xiaohan", "小寒", "Minor cold"),
         ("Dahan", "大寒", "Major cold"), ("Lichun", "立春", "Start of spring"),
         ("Yushui", "雨水", "Rain water"), ("Jingzhe", "惊蛰", "Awakening of insects")]


def utc_offset(variant: str, when_utc: datetime) -> timedelta:
    """The reference meridian's offset from UTC at an instant."""
    d = when_utc.date()
    if variant == "china":
        return timedelta(hours=8) if d >= date(1929, 1, 1) else timedelta(hours=116.4167 / 15)
    if variant == "korea":
        if d < date(1908, 4, 1):
            return timedelta(hours=126.978 / 15)
        if d < date(1912, 1, 1) or date(1954, 3, 21) <= d < date(1961, 8, 10):
            return timedelta(hours=8.5)
        return timedelta(hours=9)
    if variant == "vietnam":
        return timedelta(hours=7) if d >= date(1968, 1, 1) else timedelta(hours=8)
    return timedelta(hours=9)       # japan


def local_date(variant: str, when_utc: datetime) -> date:
    return (when_utc + utc_offset(variant, when_utc)).date()


@dataclass(frozen=True)
class LDate:
    year: int          # the Gregorian year in which this lunar year's month 1 begins
    month: int
    leap: bool
    day: int

    @property
    def zh(self) -> str:
        return f"{'闰' if self.leap else ''}{MONTH_ZH[self.month]}{DAY_ZH[self.day - 1]}"

    def __str__(self):
        return f"{'leap ' if self.leap else ''}month {self.month}, day {self.day}"


def sexagenary(year: int) -> tuple[str, str, str]:
    """(pinyin, characters, animal) of the lunar year that begins in Gregorian year `year` (1984 = Jiazi)."""
    s, b = STEMS[(year - 4) % 10], BRANCHES[(year - 4) % 12]
    return f"{s[0]}-{b[0]}", s[1] + b[1], b[2]


class EastAsianCalendar:
    calendar = "eastasian"

    def __init__(self, variant: str = "china"):
        if variant not in VARIANTS:
            raise ValueError(variant)
        self.variant = variant
        self._build()

    def _build(self):
        v = self.variant
        starts = [local_date(v, t) for t in sky_engine.event_list("phase", 0)]
        # major terms (multiples of 30 deg = even term codes), as local dates
        zq = [(local_date(v, t), k) for t, k in sky_engine.event_pairs("term") if k % 2 == 0]
        months = []          # [start, next_start, has_zq, zq_codes]
        j = 0
        for a, b in zip(starts, starts[1:]):
            codes = []
            while j < len(zq) and zq[j][0] < a:
                j += 1
            jj = j
            while jj < len(zq) and zq[jj][0] < b:
                codes.append(zq[jj][1])
                jj += 1
            months.append([a, b, codes])
        # indices of months containing the winter solstice (term 18)
        m11 = [i for i, m in enumerate(months) if 18 in m[2]]
        labels = {}
        for a, b in zip(m11, m11[1:]):
            leap_done = b - a == 12
            num = 11
            labels[a] = (11, False)
            for i in range(a + 1, b):
                if not leap_done and not months[i][2]:
                    labels[i] = (num, True)
                    leap_done = True
                else:
                    num = num % 12 + 1
                    labels[i] = (num, False)
        self._months = []
        for i in sorted(labels):
            a, b, codes = months[i]
            num, leap = labels[i]
            self._months.append({"start": a, "next": b, "month": num, "leap": leap, "length": (b - a).days,
                                 "terms": codes})
        # assign lunar years: a year begins with (regular) month 1
        year = None
        for m in self._months:
            if m["month"] == 1 and not m["leap"]:
                year = m["start"].year
            m["year"] = year if year is not None else m["start"].year - (1 if m["month"] >= 11 else 0)
        self._starts = [m["start"] for m in self._months]
        self.first_day = self._months[1]["start"]
        self.last_day = self._months[-1]["next"] - timedelta(days=1)

    # ---------------------------------------------------------------------------------------- lookups
    def covers(self, g: date) -> bool:
        return self.first_day <= g <= self.last_day

    def _idx(self, g: date) -> int:
        return bisect_right(self._starts, g) - 1

    def from_gregorian(self, g: date) -> LDate:
        m = self._months[self._idx(g)]
        return LDate(m["year"], m["month"], m["leap"], (g - m["start"]).days + 1)

    def month_of(self, g: date) -> dict:
        return self._record(self._idx(g))

    def _record(self, i: int) -> dict:
        m = self._months[i]
        return {"year": m["year"], "month": m["month"], "leap": m["leap"], "start": m["start"],
                "length": m["length"],
                "days": [(m["start"] + timedelta(days=k), k + 1, False) for k in range(m["length"])]}

    def year_months(self, y: int) -> list[dict]:
        return [self._record(i) for i, m in enumerate(self._months) if m["year"] == y]

    def to_gregorian(self, y: int, month: int, day: int, leap: bool = False) -> date | None:
        for m in self._months:
            if m["year"] == y and m["month"] == month and m["leap"] == leap:
                return m["start"] + timedelta(days=day - 1) if day <= m["length"] else None
        return None

    def observed(self, y: int, month: int, day: int) -> date | None:
        """Day `day` of regular month `month`; day 30 falls back to the last day of a 29-day month."""
        for m in self._months:
            if m["year"] == y and m["month"] == month and not m["leap"]:
                return m["start"] + timedelta(days=min(day, m["length"]) - 1)
        return None

    def new_year(self, y: int) -> date | None:
        return self.to_gregorian(y, 1, 1)

    def leap_month_of_year(self, y: int) -> int | None:
        for m in self._months:
            if m["year"] == y and m["leap"]:
                return m["month"]
        return None


@lru_cache(maxsize=4)
def calendar(variant: str) -> EastAsianCalendar:
    return EastAsianCalendar(variant)


def solar_terms_between(variant: str, start: date, end: date) -> list[tuple[date, int]]:
    """(local date, term index 0..23) of the solar terms in [start, end]."""
    out = []
    for t, k in sky_engine.event_pairs("term"):
        d = local_date(variant, t)
        if start <= d <= end:
            out.append((d, k))
    return out
