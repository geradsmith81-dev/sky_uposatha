"""Engine checks that need no extra packages:  python -m pytest tests"""
import json
import os
import sys
from datetime import date

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import eastasian_calendar as ea  # noqa: E402
import japanese_calendar as jc  # noqa: E402
import myanmar_calendar as mc  # noqa: E402
import thai_calendar as thc  # noqa: E402
import theravada_calendar as tv  # noqa: E402
import tibetan_calendar as tib  # noqa: E402


def test_tibetan_losar_janson():
    P, T = tib.TibetanCalendar("phugpa"), tib.TibetanCalendar("tsurphu")
    t1 = json.load(open(os.path.join(HERE, "tools", "ref", "janson_table1_phugpa_losar.json")))
    assert all(P.losar(int(y)) == date(int(y), *v) for y, v in t1.items())
    t9 = json.load(open(os.path.join(HERE, "tools", "ref", "janson_table9_losar_2000_2030.json")))
    assert all(T.losar(int(y)) == date(int(y), *r["tsurphu"]) for y, r in t9.items())


def test_tibetan_round_trip():
    P = tib.TibetanCalendar("phugpa")
    d = date(2026, 1, 1)
    for k in range(400):
        g = date.fromordinal(d.toordinal() + k)
        t = P.from_gregorian(g)
        assert P.to_gregorian(t.year, t.month, t.day, t.leap_month, t.leap_day) == g


def test_eastasian_known_new_years():
    C, V = ea.calendar("china"), ea.calendar("vietnam")
    assert C.new_year(2026) == date(2026, 2, 17)
    assert C.new_year(1985) == date(1985, 2, 20) and V.new_year(1985) == date(1985, 1, 21)
    assert C.leap_month_of_year(2025) == 6 and C.leap_month_of_year(2023) == 2


def test_thai_known_dates():
    c = thc.ThaiCalendar()
    m, s = c.holy_month(2026, 6)
    assert c.observed(2026, m, 15, s) == date(2026, 5, 31)
    m, s = c.holy_month(2026, 8)
    assert c.observed(2026, m, 15, s) == date(2026, 7, 29)


def test_myanmar_round_trip_and_new_year():
    for j in range(2460000, 2461000):
        m = mc.j2m(j)
        assert mc.m2j(m.my, m.mm, m.md) == j
    assert mc.to_date(mc.thingyan(1388)["new_year"]) == date(2026, 4, 17)


def test_sinhala_official_and_vesak():
    C = tv.TheravadaCalendar()
    assert C.full_moon_of(2026, 1) == date(2026, 5, 1)          # Vesak 2026
    assert C.full_moon_of(2026, 2, adhi=True) == date(2026, 5, 30)   # Adhi Poson 2026
    assert C.buddhist_era(date(2026, 12, 4)) == 2570


def test_higan_from_equinox():
    assert jc.higan(2026, True)[1] == date(2026, 3, 20)
    assert jc.higan(2026, False)[1] == date(2026, 9, 23)
