"""The app's pages. Each render_* function draws one page."""
from __future__ import annotations

import html
import io
import logging
import os
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

import calendars as cv
import device
import festivals as fv
import sects
import sky_engine as se
import theme
import theravada_calendar as tv
import tibetan_calendar as tib
from theme import bi, n

HERE = os.path.dirname(os.path.abspath(__file__))
log = logging.getLogger("skyuposatha.pages")
WEEK = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
WEEK_START = 6                      # date.weekday() of Sunday
PHASE_NAMES = ["New moon", "First quarter", "Full moon", "Last quarter"]
QUIET = {"uposatha", "monthly", "fast", "solar"}      # kinds left out of the Year list unless asked for
SIGN_EN = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn",
           "Aquarius", "Pisces"]


# ----------------------------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------------------------
def esc(s) -> str:
    return html.escape(str(s))


def card(title: str, body: str) -> str:
    return f"<div class='up-card'><h3>{title}</h3>{body}</div>"


def fmt(d: date) -> str:
    return f"{d:%a} {d.day} {d:%b %Y}"


def t24(dt) -> str:
    return "-" if dt is None else dt.strftime("%H:%M")


def days_word(k: int) -> str:
    if k == 0:
        return "today"
    if k == 1:
        return "tomorrow"
    return f"in {k} days"


def clickable(o, align_right: bool = False) -> str:
    """A holy day's chip that opens its short note."""
    c = theme.chip(o.kind, o.name, o.native, o.lang)
    text, src = fv.EXPLAIN.get(o.key, ("", ""))
    if o.key.startswith("poya_") and o.key not in fv.EXPLAIN:
        text, src = fv.EXPLAIN["poya_adhi"]
    if not text and not o.note:
        return c
    extra = f"<div class='up-muted' style='margin-top:.35rem'>{esc(o.note)}</div>" if o.note else ""
    if o.days > 1:
        extra += f"<div class='up-muted'>{fmt(o.date)} – {fmt(o.end)} ({o.days} days)</div>"
    srcs = f"<div class='up-pop-src'>Sources: {esc(src)}</div>" if src else ""
    return (f"<details class='up-pop{' up-pop-r' if align_right else ''}'><summary>{c}</summary>"
            f"<div class='up-popbody'><div class='up-pop-title'>{bi(o.name, o.native, o.lang)}</div>"
            f"<div class='up-pop-text'>{esc(text)}</div>{extra}{srcs}</div></details>")


def fit_table(headers: list, rows: list) -> str:
    """A table that fits the screen: on a phone each row becomes a small block of label: value pairs."""
    if device.phone():
        out = []
        for r in rows:
            pairs = "".join(f"<dt>{h}</dt><dd>{c}</dd>" for h, c in zip(headers[1:], r[1:]))
            out.append(f"<div class='up-ev'><div class='up-ev-h'>{r[0]}</div><dl>{pairs}</dl></div>")
        return "<div class='up-evs'>" + "".join(out) + "</div>"
    head = "<tr>" + "".join(f"<th>{h}</th>" for h in headers) + "</tr>"
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<div class='up-hscroll'><table class='up-table'>{head}{body}</table></div>"


def sky_ok() -> bool:
    try:
        se.load()
        return True
    except Exception as exc:  # noqa: BLE001 - shown to the user; the arithmetic calendars still work
        log.warning("de440s.bsp could not be loaded", exc_info=True)
        st.warning(f"The Moon's live position needs the JPL file de440s.bsp, which could not be loaded: {exc}. "
                   "The calendars themselves still work (their astronomy is precomputed).")
        return False


def date_line(view, d: date) -> str:
    di = view.day(d)
    out = esc(di.text)
    if di.native:
        out += " · " + n(di.native, di.lang)
    if di.flag:
        out += f" <span class='up-obs'>({esc(di.flag)})</span>"
    return out


def moon_events(start: date, end: date, tz: str) -> list[tuple[datetime, int]]:
    z = ZoneInfo(tz)
    out = []
    for t, k in se.event_pairs("phase"):
        loc = t.astimezone(z)
        if start <= loc.date() <= end:
            out.append((loc, k))
    return out


def range_note(view):
    st.caption(f"{view.name} is computed here from {view.first_day:%d %b %Y} to {view.last_day:%d %b %Y}.")


# ----------------------------------------------------------------------------------------------
# Today
# ----------------------------------------------------------------------------------------------
def render_today(ctx):
    view, place, today = ctx["view"], ctx["place"], ctx["today"]
    tz = ZoneInfo(place["tz"])
    now = datetime.now(tz)
    if not view.covers(today):
        st.warning("Today is outside the range of this calendar.")
        return
    m = view.month(today)
    di = view.day(today)
    head = (f"<div class='up-big'>{fmt(today)}</div>"
            f"<div style='margin:.3rem 0'>{date_line(view, today)}</div>"
            f"<div class='up-muted'>{esc(m.title)} {n(m.native, m.lang)} · {esc(m.sub)}</div>"
            f"<div class='up-muted'>{esc(view.year_text(today))}</div>")
    obs_today = view.on_days(today, today).get(today, [])
    if obs_today:
        head += "<div style='margin-top:.5rem'>" + "".join(clickable(o) for o in obs_today) + "</div>"
    st.html(card(bi(view.name, *view.native_name), head))

    # next moon day and next great festival in this calendar
    ahead = view.observances(today, today + timedelta(days=400))
    upo = [o for o in ahead if o.kind in ("uposatha", "poya") or o.key.startswith("poya_") or
           o.key in ("wan_phra", "ubote", "tib_fullmoon", "tib_newmoon", "veg_day")]
    great = [o for o in ahead if o.kind in ("great", "newyear") and o.date >= today]
    c1, c2 = st.columns(2) if not device.phone() else (st.container(), st.container())
    with c1:
        if upo:
            nxt = [o for o in upo if o.date >= today][:4]
            rows = "".join(f"<div style='margin:.25rem 0'><b>{fmt(o.date)}</b> ({days_word((o.date - today).days)}) "
                           f"{clickable(o)}</div>" for o in nxt)
            st.html(card("Next moon days", rows))
        else:
            st.html(card("Next moon days", "<div class='up-muted'>This calendar has no monthly moon days "
                                            "(Japanese temples keep the Gregorian date). Try the Moon days page.</div>"))
    with c2:
        rows = "".join(f"<div style='margin:.25rem 0'><b>{fmt(o.date)}</b> ({days_word((o.date - today).days)}) "
                       f"{clickable(o, align_right=not device.phone())}</div>" for o in great[:4])
        st.html(card("Next great festivals", rows or "<div class='up-muted'>None in the next year.</div>"))

    # the Moon
    if sky_ok():
        info = se.sun_moon_now(now.astimezone(timezone.utc))
        el = info["elongation"]
        waxing = el < 180
        evs = moon_events(today - timedelta(days=1), today + timedelta(days=32), place["tz"])
        nxt = [(t, k) for t, k in evs if t >= now][:4]
        tithi = int(el // 12) + 1
        sign = int(info["sun_sidereal"] // 30)
        body = (f"<div class='up-today-moon'>{theme.moon(info['illumination'], waxing, 86)}<div>"
                f"<div class='up-big'>{info['illumination'] * 100:.0f}% lit, {'waxing' if waxing else 'waning'}</div>"
                f"<div class='up-muted'>Lunar day (tithi) {tithi if tithi <= 15 else tithi - 15} of the "
                f"{'bright' if tithi <= 15 else 'dark'} half · the Moon is {el:.1f}° from the Sun</div>"
                f"<div class='up-muted'>The Sun is in sidereal {tv.SIGNS[sign]} ({SIGN_EN[sign]}) "
                f"{info['sun_sidereal'] % 30:.1f}° · ayanamsa {info['ayanamsa']:.3f}°</div>"
                + "".join(f"<div class='up-line'><b>{PHASE_NAMES[k]}</b> {t:%a %d %b, %H:%M} {esc(place['tz'])}</div>"
                          for t, k in nxt)
                + "</div></div>")
        st.html(card("The Moon now", body))

    # the other calendars
    rows = []
    for k in cv.ALL:
        v = ctx["views"][k]
        if v.key == view.key or not v.covers(today):
            continue
        rows.append([bi(v.name, *v.native_name), date_line(v, today)])
    st.html(card("Today in the other calendars", fit_table(["Calendar", "Date"], rows)))
    st.caption("Click a holy day's name for a short note. The Settings choose the calendar's variant, the place "
               "and which observances are shown.")


# ----------------------------------------------------------------------------------------------
# Month
# ----------------------------------------------------------------------------------------------
UPO_KEYS = {"wan_phra", "ubote", "atawaka", "amavaka", "tib_fullmoon", "tib_newmoon", "veg_day"}


def render_month(ctx):
    view, place, today = ctx["view"], ctx["place"], ctx["today"]
    akey = "anchor"
    if akey not in st.session_state:
        st.session_state[akey] = today
    anchor = st.session_state[akey]
    if not view.covers(anchor):
        anchor = min(max(anchor, view.first_day + timedelta(days=40)), view.last_day - timedelta(days=40))
        st.session_state[akey] = anchor
    m = view.month(anchor)

    c1, c2, c3, c4 = st.columns([1, 1, 1, 1.4])
    if c1.button("◀ Previous", key="prev_m", width="stretch"):
        st.session_state[akey] = m.start - timedelta(days=1)
        st.rerun()
    if c2.button("This month", key="today_m", width="stretch"):
        st.session_state[akey] = today
        st.rerun()
    if c3.button("Next ▶", key="next_m", width="stretch"):
        st.session_state[akey] = m.end + timedelta(days=1)
        st.rerun()
    picked = c4.date_input("Go to a date", value=anchor, min_value=view.first_day + timedelta(days=40),
                           max_value=view.last_day - timedelta(days=40), key=f"goto_{anchor.isoformat()}",
                           label_visibility="collapsed", format="DD/MM/YYYY")
    if picked != anchor:
        st.session_state[akey] = picked
        st.rerun()

    st.html(f"<div class='up-big'>{esc(m.title)} {n(m.native, m.lang)}</div>"
            f"<div class='up-muted'>{bi(view.name, *view.native_name)} · {fmt(m.start)} – {fmt(m.end)} · "
            f"{m.length} days</div><div class='up-muted'>{esc(m.sub)}</div>"
            + ("<div class='up-obs'>A month of the rains retreat (vassa) or a holy month.</div>" if m.shade else ""))

    days = [m.start + timedelta(days=i) for i in range(m.length)]
    hols = view.on_days(m.start, m.end)
    moon = {}
    for t, k in moon_events(m.start, m.end, place["tz"]):
        moon.setdefault(t.date(), []).append((t, k))

    def cell_lines(d):
        out = []
        right = (d.weekday() - WEEK_START) % 7 >= 4 and not device.phone()
        for o in hols.get(d, []):
            out.append(clickable(o, align_right=right))
        for t, k in moon.get(d, []):
            illum = {0: 0.0, 1: 0.5, 2: 1.0, 3: 0.5}[k]
            out.append(f"<span class='up-line'>{theme.moon(illum, k != 3, 14)} {PHASE_NAMES[k]} {t:%H:%M}</span>")
        di = view.day(d)
        if di.flag:
            out.append(f"<span class='up-line'>{esc(di.flag)}</span>")
        return "".join(out)

    def classes(d):
        cls = []
        if any(o.key in UPO_KEYS or o.kind == "poya" or o.key.startswith("poya_") for o in hols.get(d, [])):
            cls.append("up-upo")
        elif m.shade:
            cls.append("up-rains")
        if d == today:
            cls.append("up-today")
        return " ".join(cls)

    if device.phone():
        rows = []
        for d in days:
            di = view.day(d)
            cls = classes(d)
            rows.append(f"<tr><td class='{cls}' style='width:34%'><span class='up-civ'>{d.day} {d:%b}</span> "
                        f"<span class='up-muted'>{d:%a}</span><br>{n(di.corner, di.corner_lang) if di.corner_lang else esc(di.corner)}"
                        f"</td><td class='{cls}'>{cell_lines(d)}</td></tr>")
        st.html("<table class='up-list'>" + "".join(rows) + "</table>")
    else:
        lead = (m.start.weekday() - WEEK_START) % 7
        cells = ["<td class='up-empty'></td>"] * lead
        for d in days:
            di = view.day(d)
            civm = f"<span class='up-civm'>{d:%b}</span>" if (d.day == 1 or d == m.start) else ""
            corner = (f"<span class='up-ld'>{n(di.corner, di.corner_lang) if di.corner_lang else esc(di.corner)}"
                      f"</span>") if di.corner else ""
            cells.append(f"<td class='{classes(d)}'><span class='up-civ'>{d.day}</span>{civm}{corner}{cell_lines(d)}</td>")
        while len(cells) % 7:
            cells.append("<td class='up-empty'></td>")
        rows = "".join("<tr>" + "".join(cells[i:i + 7]) + "</tr>" for i in range(0, len(cells), 7))
        st.html("<table class='up-grid'><tr>" + "".join(f"<th>{w}</th>" for w in WEEK) + "</tr>" + rows + "</table>")
    kinds = {o.kind for os_ in hols.values() for o in os_}
    st.html(theme.legend(kinds or None)
            + "<div class='up-muted' style='margin-top:.3rem'>Large numbers: the civil date. Corner: the day of the "
              "lunar month (ᵈ = the dark, waning half; ′ = a repeated Tibetan day). Shaded purple: moon days. "
              "Moon phases are given in your place's time. Click a holy day's name for a short note.</div>")
    range_note(view)


# ----------------------------------------------------------------------------------------------
# Year
# ----------------------------------------------------------------------------------------------
def render_year(ctx):
    view, today = ctx["view"], ctx["today"]
    y0, y1 = view.first_day.year + 1, view.last_day.year - 1
    c1, c2 = st.columns([1, 2])
    y = c1.number_input("Year", y0, y1, min(max(today.year, y0), y1), 1, key="year_pick")
    quiet = c2.toggle("Include moon days and monthly observances", value=False, key="year_quiet")
    start, end = date(int(y), 1, 1), date(int(y), 12, 31)
    obs = [o for o in view.observances(start, end) if quiet or o.kind not in QUIET]
    st.html(f"<div class='up-big'>{int(y)} · {bi(view.name, *view.native_name)}</div>"
            f"<div class='up-muted'>{esc(view.year_text(date(int(y), 6, 30)))}</div>")
    rows = []
    for o in obs:
        cal_date = view.day(o.date)
        span = f" – {o.end:%d %b}" if o.days > 1 else ""
        rows.append([f"{fmt(o.date)}{span}", clickable(o), esc(cal_date.text) +
                     (" · " + n(cal_date.native, cal_date.lang) if cal_date.native else ""),
                     esc(o.note)])
    st.html(fit_table(["Date", "Holy day", f"{esc(view.name)} date", "Note"], rows))
    df = pd.DataFrame([{"date": o.date.isoformat(), "end": o.end.isoformat(), "name": o.name, "native": o.native,
                        "kind": o.kind, "note": o.note} for o in obs])
    c1, c2 = st.columns(2)
    c1.download_button("Download for your calendar app (.ics)", cv.to_ics(obs, f"Sky Uposatha · {view.name}"),
                       file_name=f"sky-uposatha-{view.key}-{int(y)}.ics", mime="text/calendar", width="stretch")
    c2.download_button("Download as a table (.csv)", df.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"sky-uposatha-{view.key}-{int(y)}.csv", mime="text/csv", width="stretch")
    if view.key == cv.TIBETAN:
        lm = view.cal.leap_month_of_year(int(y))
        st.caption(f"Leap month in the Tibetan year beginning {int(y)}: "
                   + (f"a second month {lm}" if lm else "none") + f" ({tib.NAME[view.cal.version]}).")
    st.caption("A holy day kept for several days is listed on its first day. The .ics file adds all-day events to "
               "Google, Apple or Outlook calendars.")


# ----------------------------------------------------------------------------------------------
# Moon days: the uposatha in several reckonings side by side
# ----------------------------------------------------------------------------------------------
def render_moon(ctx):
    place, today = ctx["place"], ctx["today"]
    st.html("<div class='up-muted'>Each Theravada reckoning fixes the four monthly moon days (uposatha) its own "
            "way, so they can fall a day apart. Here they are side by side for the next weeks, with the Moon's "
            f"phases in your time ({esc(place['tz'])}).</div>")
    weeks = st.slider("Weeks to show", 4, 26, 8, key="moon_weeks")
    start, end = today - timedelta(days=3), today + timedelta(weeks=weeks)
    full = {"uposatha": True, "monthly": True}
    cols = {
        "Sri Lanka (poya)": ctx["make_theravada"](None, "almanac", True),
        "Your place (Moon's phase)": ctx["make_theravada"](place, "phase", False),
        "Thailand (wan phra)": cv.View(cv.THAI, ctx["make_thai"]("thai"), full),
        "Myanmar (u-bok nei)": cv.View(cv.MYANMAR, ctx["views"][cv.MYANMAR].cal, full),
        "Tibet (Phugpa 8, 15, 30)": cv.View(cv.TIBETAN, ctx["make_tibetan"]("phugpa"), full),
    }
    sets = {}
    for name, v in cols.items():
        if isinstance(v, tv.TheravadaCalendar):
            sets[name] = {d: ("Full moon" if k == 15 else ("New moon" if k == 30 else "8th"))
                          for d, k, _ in v.uposatha_between(start, end)}
        else:
            got = {}
            for o in v.observances(start, end):
                if o.key in ("wan_phra", "ubote"):
                    got[o.date] = o.note.replace("waxing 8", "8th").replace("waning 8", "8th").replace("full moon", "Full moon").replace("new moon", "New moon")
                elif o.key in ("tib_medicine", "tib_fullmoon", "tib_newmoon"):
                    got[o.date] = {"tib_medicine": "8th", "tib_fullmoon": "Full moon", "tib_newmoon": "New moon"}[o.key]
            sets[name] = got
    phases = {t.date(): (t, k) for t, k in moon_events(start, end, place["tz"])}
    all_days = sorted(set().union(*[set(s) for s in sets.values()]) | set(phases))
    rows = []
    for d in all_days:
        ph = phases.get(d)
        ph_txt = f"{theme.moon({0: 0, 1: .5, 2: 1, 3: .5}[ph[1]], ph[1] != 3, 16)} {PHASE_NAMES[ph[1]]} {ph[0]:%H:%M}" if ph else ""
        cells = []
        vals = [sets[c].get(d, "") for c in cols]
        for vv in vals:
            cells.append(f"<b>{esc(vv)}</b>" if vv else "<span class='up-muted'>·</span>")
        rows.append([f"{fmt(d)}{' ◀ today' if d == today else ''}", ph_txt] + cells)
    st.html(fit_table(["Date", "The Moon (JPL)"] + [esc(c) for c in cols], rows))
    st.caption("Sri Lanka: the official poya days for 2003-2027, otherwise the JPL almanac model (the lunar day "
               "nearest 5 pm in Sri Lanka). Your place: the civil date of each phase. Thailand: the Thai lunar "
               "calendar (8th and 15th of each half; the last day of a 29-day month). Myanmar: the Myanmar "
               "calendar. Tibet: the 8th, 15th and 30th of the Phugpa calendar.")


# ----------------------------------------------------------------------------------------------
# Compare
# ----------------------------------------------------------------------------------------------
COMPARE = [
    ("New Year", [("Sinhala and Tamil New Year", "theravada", "sinhala_new_year"),
                  ("Songkran (Thailand)", "thai:thai", "songkran"), ("Thingyan atat, New Year (Myanmar)", "myanmar", "mm_new_year"),
                  ("Lunar New Year (China)", "ea:china", "lunar_new_year"), ("Seollal (Korea)", "ea:korea", "lunar_new_year"),
                  ("Tet (Vietnam)", "ea:vietnam", "lunar_new_year"), ("Losar (Phugpa)", "tib:phugpa", "losar"),
                  ("Losar (Tsurphu)", "tib:tsurphu", "losar")]),
    ("The Buddha's birth (and awakening and passing)", [
        ("Vesak Poya (Sri Lanka)", "theravada", "poya_vesak"), ("Visakha Bucha (Thailand)", "thai:thai", "visakha_bucha"),
        ("Visakha Bucha (Laos)", "thai:lao", "visakha_bucha"), ("Visak Bochea (Cambodia)", "thai:khmer", "visakha_bucha"),
        ("Kason full moon (Myanmar)", "myanmar", "mm_kason"), ("Buddha's birthday (China, 4/8)", "ea:china", "buddha_birthday"),
        ("Buddha's birthday (Korea, 4/8)", "ea:korea", "buddha_birthday"), ("Phat Dan (Vietnam, 4/15)", "ea:vietnam", "buddha_birthday"),
        ("Hanamatsuri (Japan)", "japanese", "hanamatsuri"), ("Saga Dawa Duchen (Phugpa)", "tib:phugpa", "saga_dawa"),
        ("Saga Dawa Duchen (Tsurphu)", "tib:tsurphu", "saga_dawa")]),
    ("The first sermon and the rains retreat", [
        ("Esala Poya (Sri Lanka)", "theravada", "poya_esala"), ("Asanha Bucha (Thailand)", "thai:thai", "asanha_bucha"),
        ("Waso full moon (Myanmar)", "myanmar", "mm_waso"), ("Chokhor Duchen (Phugpa)", "tib:phugpa", "chokhor"),
        ("Khao Phansa (Thailand)", "thai:thai", "khao_phansa"), ("Vas begins (Sri Lanka)", "theravada", "vas_begins"),
        ("Summer retreat (China, 4/16)", "ea:china", "summer_retreat")]),
    ("End of the rains and the Buddha's descent", [
        ("Vap Poya (Sri Lanka)", "theravada", "poya_vap"), ("Ok Phansa (Thailand)", "thai:thai", "ok_phansa"),
        ("Thadingyut (Myanmar)", "myanmar", "mm_thadingyut"), ("Lhabab Duchen (Phugpa)", "tib:phugpa", "lhabab"),
        ("Ullambana (China, 7/15)", "ea:china", "ullambana"), ("Vu Lan (Vietnam)", "ea:vietnam", "ullambana")]),
    ("The assembly of the disciples (Sangha Day)", [
        ("Navam Poya (Sri Lanka)", "theravada", "poya_navam"), ("Makha Bucha (Thailand)", "thai:thai", "makha_bucha"),
        ("Meak Bochea (Cambodia)", "thai:khmer", "makha_bucha"), ("Tabaung full moon (Myanmar)", "myanmar", "mm_tabaung")]),
    ("The awakening and the passing (East Asia, Japan)", [
        ("Bodhi Day (China, 12/8)", "ea:china", "enlightenment"), ("Seongdo-jaeil (Korea, 12/8)", "ea:korea", "enlightenment"),
        ("Jodo-e (Japan, 8 Dec)", "japanese", "jodo_e"), ("Parinirvana (China, 2/15)", "ea:china", "nirvana"),
        ("Nehan-e (Japan, 15 Feb)", "japanese", "nehan_e")]),
]


def _cal_for(ctx, spec: str):
    if spec == "theravada":
        return cv.View(cv.THERAVADA, ctx["make_theravada"](None, "almanac", True), {"uposatha": False})
    if spec == "myanmar":
        return cv.View(cv.MYANMAR, ctx["views"][cv.MYANMAR].cal, {"uposatha": False})
    if spec == "japanese":
        return cv.View(cv.JAPANESE, ctx["views"][cv.JAPANESE].cal, {"jp_sect": "none"})
    kind, var = spec.split(":")
    if kind == "thai":
        return cv.View(cv.THAI, ctx["make_thai"](var), {"uposatha": False})
    if kind == "ea":
        return cv.View(cv.EASTASIAN, ctx["make_ea"](var), {"veg": "none", "monthly": False})
    return cv.View(cv.TIBETAN, ctx["make_tibetan"](var), {"monthly": False})


def render_compare(ctx):
    today = ctx["today"]
    y = st.number_input("Year", 1915, 2148, today.year, 1, key="cmp_year")
    start, end = date(int(y), 1, 1), date(int(y), 12, 31)
    st.html("<div class='up-muted'>The same events in each calendar for one Gregorian year. Dates differ because "
            "the calendars use different months, rules and meridians; the leap months differ too.</div>")
    cache = {}
    for title, items in COMPARE:
        rows = []
        for label, spec, key in items:
            if spec not in cache:
                cache[spec] = _cal_for(ctx, spec)
            v = cache[spec]
            hits = [o for o in v.observances(start, end) if o.key == key]
            if not hits:
                rows.append([esc(label), "<span class='up-muted'>not in this year</span>", ""])
                continue
            for o in hits:
                span = f" – {o.end:%d %b}" if o.days > 1 else ""
                rows.append([esc(label), f"<b>{fmt(o.date)}{span}</b>", esc(v.day(o.date).text)])
        st.html(card(esc(title), fit_table(["Observance", "Date", "In its own calendar"], rows)))
    # Phugpa and Tsurphu, day by day
    P, T = ctx["make_tibetan"]("phugpa"), ctx["make_tibetan"]("tsurphu")
    diff_days = sum(1 for k in range(366) if (d := start + timedelta(days=k)).year == int(y)
                    and (P.from_gregorian(d).month, P.from_gregorian(d).day) != (T.from_gregorian(d).month, T.from_gregorian(d).day))
    st.html(card("Phugpa and Tsurphu",
                 f"<div>In {int(y)} the two Tibetan calendars give a different month or day on <b>{diff_days}</b> "
                 f"days. Leap month: Phugpa {P.leap_month_of_year(int(y)) or 'none'}, Tsurphu "
                 f"{T.leap_month_of_year(int(y)) or 'none'}.</div>"))


# ----------------------------------------------------------------------------------------------
# Traditions
# ----------------------------------------------------------------------------------------------
def apply_preset(preset: dict, title: str):
    """Button callback: set the app's settings to model one community's practice."""
    ss = st.session_state
    ss["school"] = preset["school"]
    ss[f"cal_{preset['school']}"] = preset["calendar"]
    for k in ("thai_variant", "ea_variant", "tib_version", "tib_school", "rule", "upo_place", "veg", "jp_sect", "obon"):
        if k in preset:
            ss[k] = preset[k]
    ss["navayana"] = bool(preset.get("navayana", False))
    ss["_preset_msg"] = title


def _preset_text(pr: dict) -> str:
    parts = [cv.SCHOOL_NAME[pr["school"]][0], cv.NAME[pr["calendar"]]]
    if "thai_variant" in pr:
        parts.append(cv.THAI_VARIANTS[pr["thai_variant"]])
    if "ea_variant" in pr:
        parts.append({"china": "China", "korea": "Korea", "vietnam": "Vietnam", "japan": "Japan"}[pr["ea_variant"]])
    if "tib_version" in pr:
        parts.append(tib.NAME[pr["tib_version"]])
    if "rule" in pr:
        parts.append(tv.RULES[pr["rule"]] + (" at your place" if pr.get("upo_place") == "local" else ", Sri Lanka"))
    if pr.get("veg", "none") != "none":
        parts.append("vegetarian days: " + cv.VEG[pr["veg"]])
    if "jp_sect" in pr:
        parts.append(fv.JP_SECTS[pr["jp_sect"]])
    if "obon" in pr:
        parts.append("Obon " + pr["obon"])
    return " · ".join(parts)


def render_traditions(ctx):
    msg = st.session_state.pop("_preset_msg", None)
    if msg:
        st.success(f"Settings now model: {msg}. Open Today, Month or Year to see the dates.")
    st.html("<div class='up-muted'>The schools and communities of Buddhism, listed under the calendar each keeps. "
            "Press <b>Use</b> to set the app to model that practice: the calendar, its variant and the holy days "
            "shown. Practice varies within every group, so these are models of the main practice named.</div>")
    byc = sects.by_calendar()
    phone = device.phone()
    k = 0
    for cal, cal_title in sects.CAL_ORDER:
        rows = byc.get(cal, [])
        if not rows:
            continue
        st.html(f"<h3 style='margin:.9rem 0 .1rem 0'>{bi(cal_title, *cv.NATIVE[cal])}</h3>"
                f"<div class='up-muted' style='margin-bottom:.3rem'>{esc(cv.HELP[cal])}</div>")
        for s_, label, preset in rows:
            k += 1
            nat = s_.get("native") or ("", "")
            body = (f"<div class='up-card' style='margin-bottom:.35rem;padding:.55rem .8rem'>"
                    f"<b>{bi(s_['name'], nat[0], nat[1])}</b> · <span class='up-muted'>{esc(s_['group'])}</span>"
                    f"<div>{esc(label)}</div>"
                    f"<div class='up-muted' style='font-size:.82rem'>{esc(_preset_text(preset))}</div></div>")
            if phone:
                st.html(body)
                st.button("Use", key=f"use_{k}", on_click=apply_preset, args=(preset, f"{s_['name']} — {label}"),
                          width="stretch")
            else:
                c1, c2 = st.columns([6, 1], vertical_alignment="center")
                c1.html(body)
                c2.button("Use", key=f"use_{k}", on_click=apply_preset, args=(preset, f"{s_['name']} — {label}"),
                          width="stretch")
    none = [s_ for s_ in sects.SECTS if not s_["uses"]]
    if none:
        st.html("<h3 style='margin:.9rem 0 .1rem 0'>Not computed here</h3>"
                + "".join(f"<div class='up-card' style='margin-bottom:.35rem;padding:.55rem .8rem'><b>{esc(s_['name'])}</b>"
                          f" · <span class='up-muted'>{esc(s_['group'])}</span><div>{esc(s_['how'])}</div></div>"
                          for s_ in none))
    st.html("<h3 style='margin:.9rem 0 .1rem 0'>The traditions in detail</h3>")
    for g, _ in sects.GROUPS:
        for s_ in [x for x in sects.SECTS if x["group"] == g and x["uses"]]:
            with st.expander(f"{s_['name']}  ({g})"):
                st.markdown(f"**Where:** {s_['where']}")
                st.markdown(s_["how"])
                st.caption(f"Sources: {s_['src']}")


# ----------------------------------------------------------------------------------------------
# How it works
# ----------------------------------------------------------------------------------------------
def render_about(ctx):
    path = os.path.join(HERE, "HOW_IT_WORKS.md")
    try:
        with open(path, encoding="utf-8") as f:
            st.markdown(f.read())
    except OSError:
        st.caption("HOW_IT_WORKS.md is missing from this copy of the app.")
    st.markdown("### Guide to the holy days")
    st.caption("The same notes open when you click a day's name anywhere in the app. They were written for this "
               "app from general knowledge and are not a substitute for a teacher or a temple's own calendar.")
    for key, (text, src) in fv.EXPLAIN.items():
        en, names, kind = fv.FEASTS[key]
        nat = next(iter(names.items()), ("", ""))
        with st.expander(f"{en}" + (f" · {nat[1]}" if nat[1] else "")):
            st.markdown(text)
            st.caption(f"Sources: {src}")
    try:
        lo, hi = se.ephemeris_range()
        _, _, name = se.load()
        st.caption(f"Ephemeris in use: {name}, valid {lo:%d %b %Y} – {hi:%d %b %Y}.")
    except Exception:  # noqa: BLE001 - the page still shows; the ephemeris problem is logged
        log.info("ephemeris range not available", exc_info=True)
