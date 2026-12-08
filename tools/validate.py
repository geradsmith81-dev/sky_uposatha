"""Check every calendar against independent reference data and print the results (docs/VALIDATION.md).

    pip install -r requirements-validation.txt
    python tools/validate.py

References:
  Tibetan    S. Janson, Tibetan calendar mathematics (2007, arXiv:1401.6285): Table 1 (Phugpa Losar 1927-2046),
             Table 7 (leap months 2000-2020), Table 8 (repeated and skipped days, 2012), Table 9 (Phugpa and
             Tsurphu Losar 2000-2030), transcribed in tools/ref/.
  East Asian the Hong Kong Observatory tables 1900-2099 (lunardate package) and KASI's Korean data 1900-2050
             (korean-lunar-calendar package).
  Sinhala    the Government of Sri Lanka's poya days 2003-2027 (holidays package), in data/.
  Thai       the Thai year-type tables of the holidays package (its holy-day functions and Buddhist sabbaths).
  Myanmar    the holidays package's independent Myanmar implementation (full moons 1940-2099, Thingyan).
  Mongolia   Tsagaan Sar 2004-2030 (holidays package) against the Tsurphu Losar.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import eastasian_calendar as ea  # noqa: E402
import myanmar_calendar as mc  # noqa: E402
import thai_calendar as thc  # noqa: E402
import theravada_calendar as tv  # noqa: E402
import tibetan_calendar as tib  # noqa: E402

REF = os.path.join(HERE, "tools", "ref")
results = {}


def report(name, ok, total, note=""):
    results[name] = (ok, total, note)
    print(f"{name:58s} {ok:6d} / {total:<6d} {note}")


def tibetan():
    P, T = tib.TibetanCalendar("phugpa"), tib.TibetanCalendar("tsurphu")
    t1 = json.load(open(os.path.join(REF, "janson_table1_phugpa_losar.json")))
    report("Tibetan: Phugpa Losar 1927-2046 (Janson Table 1)",
           sum(P.losar(int(y)) == date(int(y), *v) for y, v in t1.items()), len(t1))
    t9 = json.load(open(os.path.join(REF, "janson_table9_losar_2000_2030.json")))
    for v, c in (("phugpa", P), ("tsurphu", T)):
        report(f"Tibetan: {v} Losar 2000-2030 (Janson Table 9)",
               sum(c.losar(int(y)) == date(int(y), *r[v]) for y, r in t9.items()), len(t9))
    t7 = {"phugpa": {2000: 1, 2002: 10, 2005: 6, 2008: 3, 2010: 11, 2013: 8, 2016: 4, 2019: 1},
          "tsurphu": {2000: 8, 2003: 4, 2006: 1, 2008: 9, 2011: 6, 2014: 2, 2016: 11, 2019: 7}}
    for v, c in (("phugpa", P), ("tsurphu", T)):
        got = {y: c.leap_month_of_year(y) for y in range(2000, 2021) if c.leap_month_of_year(y)}
        report(f"Tibetan: {v} leap months 2000-2020 (Janson Table 7)",
               sum(got.get(y) == m for y, m in t7[v].items()) - len(set(got) - set(t7[v])), len(t7[v]))
    t8 = {"phugpa": {1: [5, -19], 2: [9, -12, -25, 27], 3: [-17], 4: [3, -10], 5: [-13, 29], 6: [-6], 7: [-9, 25],
                     8: [-1], 9: [-5, 20, -29], 10: [], 11: [-3, 13, -27], 12: [17, -21]},
          "tsurphu": {1: [4, -20], 2: [8, -13], 3: [-17], 4: [2, -11], 5: [-14, 28], 6: [-6], 7: [-9, 25], 8: [-2],
                      9: [-6, 19, -29], 10: [], 11: [-3, 12, -28], 12: [15, -22]}}
    for v, c in (("phugpa", P), ("tsurphu", T)):
        ok = 0
        for M, exp in t8[v].items():
            days = c._month_days(c.true_month(2012, M, False))
            nums = [d for _, d, _ in days]
            got = sorted([d for _, d, lp in days if lp] + [-d for d in range(1, 31) if d not in nums], key=abs)
            ok += got == sorted(exp, key=abs)
        report(f"Tibetan: {v} repeated/skipped days 2012 (Janson Table 8), months", ok, 12)


def eastasian():
    try:
        from lunardate import LunarDate
        from korean_lunar_calendar import KoreanLunarCalendar
    except ImportError:
        print("East Asian: install lunardate and korean-lunar-calendar to check")
        return
    C, K = ea.calendar("china"), ea.calendar("korea")
    bad, n, d = [], 0, date(1900, 2, 1)
    while d < date(2100, 1, 1):
        lu = LunarDate.from_solar_date(d.year, d.month, d.day)
        g = C.from_gregorian(d)
        n += 1
        if (lu.year, lu.month, lu.day, lu.isLeapMonth) != (g.year, g.month, g.day, g.leap):
            bad.append(d)
        d += timedelta(days=1)
    report("East Asian: China vs Hong Kong Observatory, days 1900-2099", n - len(bad), n,
           "differing years: " + ", ".join(str(y) for y in sorted({b.year for b in bad})))
    kc = KoreanLunarCalendar()
    bad, n, d = [], 0, date(1900, 2, 1)
    while d < date(2050, 12, 1):
        kc.setSolarDate(d.year, d.month, d.day)
        g = K.from_gregorian(d)
        n += 1
        if (kc.lunarYear, kc.lunarMonth, kc.lunarDay, kc.isIntercalation) != (g.year, g.month, g.day, g.leap):
            bad.append(d)
        d += timedelta(days=1)
    report("East Asian: Korea vs KASI, days 1900-2050", n - len(bad), n,
           "differing years: " + ", ".join(str(y) for y in sorted({b.year for b in bad})))


def sinhala():
    ref = tv.official_table()
    C = tv.TheravadaCalendar(official=False)
    dates = names = 0
    for d, name in ref.items():
        m = [m for m in C._months if abs((m.days[15] - d).days) <= 2][0]
        dates += m.days[15] == d
        names += m.sinhala[0] == name
    report("Sinhala: computed poya dates vs official 2003-2027", dates, len(ref), "(JPL model, no table)")
    report("Sinhala: computed month names vs official 2003-2027", names, len(ref), "(adhi naming 2004, 2023)")
    O = tv.TheravadaCalendar(official=True)
    report("Sinhala: with the official table", sum(any(m.days[15] == d for m in O._months) for d in ref), len(ref))


def thai():
    try:
        from holidays.calendars.thai import KHMER_CALENDAR, _ThaiLunisolar
    except ImportError:
        print("Thai: install holidays to check")
        return
    T, K = _ThaiLunisolar(), _ThaiLunisolar(KHMER_CALENDAR)
    tests = {"visakha_bucha_date": (6, 15), "makha_bucha_date": (3, 15), "asarnha_bucha_date": (8, 15),
             "khao_phansa_date": (8, 16), "atthami_bucha_date": (6, 23), "loy_krathong_date": (12, 15),
             "ok_phansa_date": (11, 15)}
    ok = tot = 0
    for variant, ref in (("thai", T), ("khmer", K)):
        c = thc.ThaiCalendar(variant)
        for y in range(1914, 2157):
            for f, (m, d) in tests.items():
                r = getattr(ref, f)(y)
                if r is None:
                    continue
                mm, second = c.holy_month(y, m)
                tot += 1
                ok += c.observed(y, mm, d, second) == r
    report("Thai/Khmer: holy days 1914-2156 vs holidays library", ok, tot)
    c = thc.ThaiCalendar()
    ok = 0
    for y in range(1915, 2156):
        got = set()
        for ly in (y, y + 1):
            for rec in c.year_months(ly):
                got |= {d for d, _ in c.uposatha(rec) if d.year == y}
        ok += got == T.buddhist_sabbath_dates(y)
    report("Thai: wan phra days, whole years 1915-2155", ok, 241)
    known = {2023: date(2023, 6, 3), 2024: date(2024, 5, 22), 2025: date(2025, 5, 11), 2026: date(2026, 5, 31)}
    report("Thai: Visakha Bucha 2023-2026 (announced dates)",
           sum(c.observed(y, *c.holy_month(y, 6)[:1], 15, c.holy_month(y, 6)[1]) == d for y, d in known.items()), 4)


def myanmar():
    try:
        from holidays.calendars.burmese import _BurmeseLunisolar
    except ImportError:
        print("Myanmar: install holidays to check")
        return
    b, C = _BurmeseLunisolar(), mc.MyanmarCalendar()
    checks = {"kason": (2, 15), "waso": (4, 15), "thadingyut": (7, 15), "tazaungmon": (8, 15)}
    ok = tot = 0
    for gy in range(1940, 2100):
        my = gy - 638
        for name, (mm, md) in checks.items():
            ref = getattr(b, f"{name}_full_moon_date")(gy)
            if ref is None:
                continue
            tot += 1
            ok += ref in [C.observed(y, mm, md) for y in (my - 1, my, my + 1)]
        ref = b.tabaung_full_moon_date(gy)          # the library gives the Tabaung that ends ME year gy - 638
        if ref is not None:
            tot += 1
            ok += ref == C.observed(my, 12, 15)
    report("Myanmar: full-moon festivals 1940-2099 vs holidays library", ok, tot)
    ok = tot = 0
    for gy in range(1940, 2100):
        ref = b.thingyan_dates(gy)
        if not ref:
            continue
        th = mc.thingyan(gy - 638)
        tot += 1
        ok += ref[0] in (mc.to_date(th["akyo"]), mc.to_date(th["akya"]))
    report("Myanmar: Thingyan 1940-2099 vs holidays library", ok, tot)


def mongolia():
    try:
        import holidays
    except ImportError:
        return
    mn = holidays.country_holidays("MN", years=range(2004, 2031))
    first = {}
    for d, nm in sorted(mn.items()):
        if "Tsagaan" in nm or "Цагаан" in nm:
            first.setdefault(d.year, d)
    T = tib.TibetanCalendar("tsurphu")
    report("Mongolia: Tsagaan Sar 2004-2030 vs Tsurphu Losar", sum(T.losar(y) == d for y, d in first.items()), len(first))


if __name__ == "__main__":
    tibetan()
    eastasian()
    sinhala()
    thai()
    myanmar()
    mongolia()
    bad = [k for k, (ok, tot, _) in results.items() if ok != tot]
    print(f"\n{len(results)} checks; not complete: {len(bad)}")
