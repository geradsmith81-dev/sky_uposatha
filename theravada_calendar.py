"""
The Theravada uposatha calendar, computed from NASA JPL DE440s: the Sinhala (Sri Lankan) reckoning, which
names each full-moon poya after the lunar month, and can be computed for any place.

Uposatha days (the four observance days of each lunar month):
  atawaka (8th of the bright half)  lunar day 8,  centred on the first quarter (elongation 90 deg)
  pasalosvaka (full-moon poya)      lunar day 15, centred at elongation 174 deg
  atawaka (8th of the dark half)    lunar day 23, centred on the last quarter (270 deg)
  amavaka (new-moon day)            lunar day 30, centred at 354 deg

Two rules give the civil day:
  "almanac"  the day whose 5 pm (local time) is nearest the middle of that lunar day. This models the
             Sri Lankan almanac: it gives the official full-moon poya on 301 of the 309 poya days of
             2003-2027 (the rest are one day off).
  "phase"    the local civil date on which the Moon's phase itself (new, quarter, full) falls.

Months run from the day after one new-moon day to the next new-moon day, and are named by the sidereal
sign the Sun enters during the lunation (true-Citra ayanamsa, sky_engine.ayanamsa): Mesa -> Citta (Bak),
Vasabha -> Vesakha (Vesak), and so on. A lunation in which the Sun enters no sign is an extra month (adhi),
named after the month that follows it. This reproduces the official month names of 306 of the 309 poya
days of 2003-2027; Sri Lanka named the extra month of 2004 and 2023 "Adhi Esala" where the rule gives
"Adhi Nikini".

For Sri Lanka the official poya dates and names of 2003-2027 (Government of Sri Lanka, via the
`holidays` library, MIT) replace the computed ones when "official" is on.
"""
from __future__ import annotations

import bisect
import json
import os
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from functools import lru_cache
from zoneinfo import ZoneInfo

import sky_engine

HERE = os.path.dirname(os.path.abspath(__file__))
OFFICIAL_FILE = os.path.join(HERE, "data", "srilanka_poya_2003_2027.json")
COLOMBO = {"name": "Colombo", "lat": 6.9271, "lon": 79.8612, "tz": "Asia/Colombo"}

# months by the sidereal sign the Sun enters in them (0 = Mesa/Aries)
PALI = ["Citta", "Vesakha", "Jettha", "Asalha", "Savana", "Potthapada", "Assayuja", "Kattika", "Maggasira",
        "Phussa", "Magha", "Phagguna"]
SINHALA = [("Bak", "බක්"), ("Vesak", "වෙසක්"), ("Poson", "පොසොන්"), ("Esala", "ඇසල"), ("Nikini", "නිකිණි"),
           ("Binara", "බිනර"), ("Vap", "වප්"), ("Il", "ඉල්"), ("Unduvap", "උඳුවප්"), ("Duruthu", "දුරුතු"),
           ("Navam", "නවම්"), ("Medin", "මැදින්")]
ADHI = ("Adhi", "අධි")
SIGNS = ["Mesa", "Vasabha", "Methuna", "Kakkata", "Siha", "Kanna", "Tula", "Vicchika", "Dhanu", "Makara",
         "Kumbha", "Mina"]
UPOSATHA = {8: ("Atawaka (8th of the bright half)", "අටවක"), 15: ("Full-moon poya", "පසළොස්වක"),
            23: ("Atawaka (8th of the dark half)", "අටවක"), 30: ("New-moon day", "අමාවක")}
RULES = {"almanac": "Sri Lankan almanac (lunar day nearest 5 pm)", "phase": "Day of the Moon's phase"}


@lru_cache(maxsize=1)
def official_table() -> dict:
    """{date: 'Vesak' | 'Adhi Poson' ...} of official Sri Lankan full-moon poya days, 2003-2027."""
    with open(OFFICIAL_FILE, encoding="utf-8") as fh:
        return {date.fromisoformat(k): v for k, v in json.load(fh).items()}


@dataclass(frozen=True)
class Month:
    start: date
    end: date                  # the new-moon day that closes the month
    sign: int                  # 0..11; for an adhi month, the sign of the month it precedes
    adhi: bool
    days: dict                 # {8: date, 15: date, 23: date, 30: date}
    full_moon_utc: datetime

    @property
    def length(self) -> int:
        return (self.end - self.start).days + 1

    @property
    def pali(self) -> str:
        return ("Adhika " if self.adhi else "") + PALI[self.sign]

    @property
    def sinhala(self) -> tuple[str, str]:
        en, si = SINHALA[self.sign]
        return (f"{ADHI[0]} {en}", f"{ADHI[1]} {si}") if self.adhi else (en, si)


class TheravadaCalendar:
    calendar = "theravada"

    def __init__(self, place: dict | None = None, rule: str = "almanac", official: bool = True):
        self.place = place or COLOMBO
        self.rule = rule
        self.tz = ZoneInfo(self.place["tz"])
        self.official = official and self.place.get("tz") == "Asia/Colombo"
        self._labels: dict = {}
        self._build()

    # ---------------------------------------------------------------------------------------- building
    def _day(self, t_utc: datetime) -> date:
        """Civil day of an uposatha centred at t_utc, by the chosen rule."""
        local = t_utc.astimezone(self.tz)
        if self.rule == "phase":
            return local.date()
        best, bd = None, None
        for k in (-1, 0, 1):
            d = local.date() + timedelta(days=k)
            five = datetime.combine(d, time(17, 0), tzinfo=self.tz)
            dist = abs((five - local).total_seconds())
            if bd is None or dist < bd:
                best, bd = d, dist
        return best

    def _build(self):
        if self.rule == "phase":
            mids = {8: sky_engine.event_list("phase", 1), 15: sky_engine.event_list("phase", 2),
                    23: sky_engine.event_list("phase", 3), 30: sky_engine.event_list("phase", 0)}
        else:
            mids = {8: sky_engine.event_list("phase", 1), 15: sky_engine.event_list("tithi_mid", 15),
                    23: sky_engine.event_list("phase", 3), 30: sky_engine.event_list("tithi_mid", 30)}
        new_moons = sky_engine.event_list("phase", 0)
        full_moons = sky_engine.event_list("phase", 2)
        sank = sky_engine.event_pairs("sankranti")
        sank_t = [t for t, _ in sank]
        ends = [self._day(t) for t in mids[30]]
        months = []
        for i in range(len(new_moons) - 1):
            a, b = new_moons[i], new_moons[i + 1]
            # the lunation's uposatha centres
            centres = {}
            for k in (8, 15, 23):
                j = bisect.bisect_left(mids[k], a)
                if j < len(mids[k]) and mids[k][j] < b:
                    centres[k] = mids[k][j]
            j = bisect.bisect_left(mids[30], a + timedelta(days=15))
            if len(centres) < 3 or j >= len(mids[30]) or mids[30][j] > b + timedelta(days=1):
                continue
            centres[30] = mids[30][j]
            fm = full_moons[bisect.bisect_left(full_moons, a)]
            lo, hi = bisect.bisect_left(sank_t, a), bisect.bisect_left(sank_t, b)
            if hi > lo:
                sign, adhi = sank[lo][1], False
            else:
                sign, adhi = sank[hi][1] if hi < len(sank) else 0, True
            months.append({"days": {k: self._day(t) for k, t in centres.items()}, "sign": sign, "adhi": adhi,
                           "fm": fm})
        out = []
        for prev, cur in zip(months, months[1:]):
            out.append(Month(prev["days"][30] + timedelta(days=1), cur["days"][30], cur["sign"], cur["adhi"],
                             cur["days"], cur["fm"]))
        if self.official:
            out = self._apply_official(out)
        self._months = out
        self._starts = [m.start for m in out]
        self.first_day = out[0].start
        self.last_day = out[-1].end

    def _apply_official(self, months: list[Month]) -> list[Month]:
        table = official_table()
        res = []
        for m in months:
            hits = [(d, n) for d, n in table.items() if abs((d - m.days[15]).days) <= 2]
            if hits:
                d, name = hits[0]
                adhi = name.startswith("Adhi ")
                sign = [s[0] for s in SINHALA].index(name.split()[-1])
                days = dict(m.days)
                days[15] = d
                m = Month(m.start, m.end, sign, adhi, days, m.full_moon_utc)
            res.append(m)
        return res

    # ---------------------------------------------------------------------------------------- lookups
    def covers(self, g: date) -> bool:
        return self.first_day <= g <= self.last_day

    def _month(self, g: date) -> Month:
        return self._months[bisect.bisect_right(self._starts, g) - 1]

    def month_of(self, g: date) -> dict:
        return self._record(self._month(g))

    def _record(self, m: Month) -> dict:
        n = m.length
        return {"start": m.start, "length": n, "sign": m.sign, "leap": m.adhi, "month_obj": m,
                "days": [(m.start + timedelta(days=k), k + 1, False) for k in range(n)]}

    def months_between(self, start: date, end: date) -> list[Month]:
        return [m for m in self._months if m.end >= start and m.start <= end]

    def day_labels(self, m: Month) -> dict:
        """{date: (bright, n)}: the half of the month and the number of the lunar day (tithi) current at 5 pm
        local time, as the almanac numbers days; uposatha days carry their own numbers (8, 15, 8, 15)."""
        hit = self._labels.get(m.start)
        if hit is not None:
            return hit
        days = [m.start + timedelta(days=k) for k in range(m.length)]
        out = {}
        try:
            when = [datetime.combine(d, time(17, 0), tzinfo=self.tz).astimezone(timezone.utc) for d in days]
            el = sky_engine.moon_elongation(when)
            tithis = [int(e // 12) + 1 for e in el]
        except sky_engine.EphemerisMissing:
            tithis = [None] * len(days)
        for d, t in zip(days, tithis):
            bright = d <= m.days[15]
            if t is None:
                n = (d - m.start).days + 1 if bright else (d - m.days[15]).days
            else:
                n = t if t <= 15 else t - 15
                if bright and t > 15:
                    n = 1 if d - m.start < timedelta(days=3) else 15
                if not bright and t <= 15:
                    n = 15 if t > 10 else 1
            out[d] = (bright, n)
        for k, (bright, num) in {8: (True, 8), 15: (True, 15), 23: (False, 8), 30: (False, 15)}.items():
            if m.days[k] in out:
                out[m.days[k]] = (bright, num)
        self._labels[m.start] = out
        return out

    def from_gregorian(self, g: date) -> dict:
        m = self._month(g)
        day = (g - m.start).days + 1
        upo = next((k for k, d in m.days.items() if d == g), None)
        bright, fortnight_day = self.day_labels(m)[g]
        return {"month": m, "day": day, "bright": bright, "fortnight_day": fortnight_day, "uposatha": upo}

    def uposatha_between(self, start: date, end: date) -> list[tuple[date, int, Month]]:
        out = []
        for m in self.months_between(start, end):
            for k in (8, 15, 23, 30):
                d = m.days[k]
                if start <= d <= end:
                    out.append((d, k, m))
        return sorted(out, key=lambda x: x[0])

    def full_moon_of(self, year: int, sign: int, adhi: bool = False) -> date | None:
        """The full-moon poya of the month `sign` whose full moon falls in Gregorian year `year`."""
        for m in self._months:
            if m.sign == sign and m.adhi == adhi and m.days[15].year == year:
                return m.days[15]
        return None

    def buddhist_era(self, g: date) -> int:
        """Sri Lankan Buddhist Era: CE + 544 from the Vesak full moon, CE + 543 before it."""
        vesak = self.full_moon_of(g.year, 1)
        return g.year + (544 if vesak and g >= vesak else 543)
