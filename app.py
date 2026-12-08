"""Sky Uposatha · 𑀉𑀧𑁄𑀲𑀣 — the Buddhist calendars of Theravada, Mahayana and Vajrayana, from NASA JPL astronomy.

Run:  streamlit run app.py
"""
import logging
import os
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import streamlit as st  # noqa: E402

st.set_page_config(page_title="Sky Uposatha · Buddhist calendars", page_icon=os.path.join(HERE, "assets", "uposatha_icon.png"),
                   layout="wide", initial_sidebar_state="auto")

import desktop as dk  # noqa: E402  (desktop-only controls; inert on the hosted copy)

dk.require_password(st)

import calendars as cv  # noqa: E402
import device  # noqa: E402
import eastasian_calendar as ea  # noqa: E402
import festivals as fv  # noqa: E402
import japanese_calendar as jc  # noqa: E402
import locator  # noqa: E402
import myanmar_calendar as mc  # noqa: E402
import pages  # noqa: E402
import places  # noqa: E402
import sky_engine  # noqa: E402
import thai_calendar as thc  # noqa: E402
import theme  # noqa: E402
import theravada_calendar as tv  # noqa: E402
import tibetan_calendar as tib  # noqa: E402
from zoneinfo import ZoneInfo  # noqa: E402

theme.apply()

PAGES = {
    "Today": "Today",
    "Traditions": "Traditions",
    "Month": "Month",
    "Year": "Year & holy days",
    "Moon": "Moon days",
    "Compare": "Compare",
    "About": "How it works",
}
RENDER = {"Today": pages.render_today, "Traditions": pages.render_traditions, "Month": pages.render_month,
          "Year": pages.render_year, "Moon": pages.render_moon, "Compare": pages.render_compare,
          "About": pages.render_about}


# ---------------------------------------------------------------------------------------------- calendars (cached)
@st.cache_resource(show_spinner="Working out the poya days from the Moon…", max_entries=8)
def theravada_cal(lat, lon, tz, name, rule, official):
    place = None if lat is None else {"name": name, "lat": lat, "lon": lon, "tz": tz}
    return tv.TheravadaCalendar(place, rule, official)


@st.cache_resource(show_spinner=False, max_entries=3)
def thai_cal(variant):
    return thc.ThaiCalendar(variant)


@st.cache_resource(show_spinner=False, max_entries=1)
def myanmar_cal():
    return mc.MyanmarCalendar()


@st.cache_resource(show_spinner="Placing the new moons and solar terms…", max_entries=4)
def ea_cal(variant):
    return ea.EastAsianCalendar(variant)


@st.cache_resource(show_spinner=False, max_entries=3)
def japanese_cal(obon):
    return jc.JapaneseCalendar(obon)


@st.cache_resource(show_spinner=False, max_entries=2)
def tibetan_cal(version):
    return tib.TibetanCalendar(version)


def make_theravada(place, rule, official):
    if place is None:
        return theravada_cal(None, None, "Asia/Colombo", "Colombo", rule, official)
    return theravada_cal(round(float(place["lat"]), 3), round(float(place["lon"]), 3), place["tz"],
                         place.get("name", ""), rule, official)


def _idx(key, options, default):
    """index= for a widget, unless a preset has already put its value in session state."""
    return {} if key in st.session_state else {"index": list(options).index(default)}


# ---------------------------------------------------------------------------------------------- where the user is
def _browser_tz():
    """The browser's time zone, if it is one this computer knows (the browser can send any text)."""
    try:
        tz = st.context.timezone
    except Exception:  # noqa: BLE001 - optional browser detail; None makes the app use the place's own zone
        logging.getLogger("skyuposatha.app").debug("browser time zone not available", exc_info=True)
        return None
    if not isinstance(tz, str) or not tz or len(tz) > 64:
        return None
    try:
        ZoneInfo(tz)
    except (KeyError, ValueError, OSError):
        return None
    return tz


if "place" not in st.session_state:
    guess = locator.place_from_timezone(_browser_tz())
    if guess is None:
        guess = dict(places.PRESETS[0], label="Bodh Gaya, India", src="default")
    st.session_state["place"] = guess
    st.session_state["place_src"] = guess["src"]


def _on_pick():
    v = st.session_state.get("locator")
    p = v.get("pick") if hasattr(v, "get") else getattr(v, "pick", None)
    if not isinstance(p, dict) or "lat" not in p:
        return
    try:
        lat, lon = float(p["lat"]), float(p["lon"])
    except (TypeError, ValueError):
        return
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return
    if p.get("auto") and st.session_state.get("place_src") == "manual":
        return
    acc = p.get("acc") if isinstance(p.get("acc"), (int, float)) else None
    st.session_state["place"] = locator.place_from_device(lat, lon, acc, _browser_tz())
    st.session_state["place_src"] = "gps"


def _set_manual(pl: dict):
    st.session_state["place"] = dict(pl, src="manual")
    st.session_state["place_src"] = "manual"


# ---------------------------------------------------------------------------------------------- school, calendar, page
if "school" not in st.session_state:
    st.session_state["school"] = "theravada"
theme.header(school=st.session_state["school"])

phone = device.phone()
c0, c1, c2 = (st.columns([1.2, 2.6, 3.2]) if not phone else (st.container(), st.container(), st.container()))
with c0:
    school = st.radio("School", cv.SCHOOLS, key="school", horizontal=True,
                      format_func=lambda s: cv.SCHOOL_NAME[s][0],
                      help="Theravada, Mahayana or Vajrayana: this sets the calendar shown first. Every calendar "
                           "can be chosen under any school.")
with c1:
    cal_key = st.radio("Calendar", cv.ALL, key=f"cal_{school}", **_idx(f"cal_{school}", cv.ALL, cv.DEFAULTS[school]),
                       horizontal=True, format_func=lambda k: cv.NAME[k],
                       help=" ".join(f"{cv.NAME[k]}: {cv.HELP[k]}" for k in cv.ALL))
with c2:
    page = st.radio("Page", list(PAGES), key="page", horizontal=True, format_func=lambda k: PAGES[k],
                    label_visibility="collapsed" if not phone else "visible")

_pl = st.session_state["place"]
_how = {"gps": "from your device", "timezone": "first guess from your time zone",
        "manual": "chosen by you", "default": "starting place"}.get(st.session_state.get("place_src"), "")
locator.show(f"{_pl.get('label', _pl['name'])}  ({_how})",
             auto=st.session_state.get("place_src") in ("default", "timezone"), on_pick=_on_pick)

# ---------------------------------------------------------------------------------------------- settings
device.switch()
panel = device.input_panel("Settings: place, calendars, holy days")
with panel:
    st.subheader("Your place")
    q = st.text_input("Search for a town or city", key="place_q", placeholder="e.g. Kandy, Chiang Mai, Kyoto, Lhasa")
    if q.strip():
        res = places.search(q)
        if res:
            pick = st.selectbox("Matches", range(len(res)), key="place_pick", format_func=lambda i: places.label(res[i]))
            if st.button("Use this place", key="place_use", width="stretch"):
                r = res[pick]
                _set_manual({"name": r["name"], "country": r["country"], "lat": r["lat"], "lon": r["lon"],
                             "tz": r["tz"], "label": places.label(r)})
                st.rerun()
        else:
            st.caption("No town of 15,000+ people by that name. Try a nearby city, or enter coordinates below.")
    pre = st.selectbox("…or a place of the Buddhist world", ["—"] + [p["name"] for p in places.PRESETS], key="place_preset")
    if pre != "—" and st.session_state.get("_last_preset") != pre:
        st.session_state["_last_preset"] = pre
        p = dict(next(x for x in places.PRESETS if x["name"] == pre))
        p["label"] = p["name"]
        _set_manual(p)
        st.rerun()
    place = st.session_state["place"]
    place.setdefault("label", place["name"])
    with st.expander("Exact coordinates"):
        lat = st.number_input("Latitude (° north, negative = south)", -89.0, 89.0, float(place["lat"]), 0.0001,
                              format="%.4f", key=f"lat_{place['name']}_{place['lat']:.4f}")
        lon = st.number_input("Longitude (° east, negative = west)", -180.0, 180.0, float(place["lon"]), 0.0001,
                              format="%.4f", key=f"lon_{place['name']}_{place['lon']:.4f}")
        place = dict(place, lat=lat, lon=lon)
        st.caption(f"Time zone: {place['tz']}")
    st.caption(f"Using: {place['label']}")

    st.subheader("Theravada")
    rule = st.radio("Uposatha days", list(tv.RULES), key="rule", format_func=lambda k: tv.RULES[k],
                    help="Sri Lankan almanac: the lunar day whose middle is nearest 5 pm, which reproduces the "
                         "official poya days 301 times in 309. Day of the Moon's phase: the date on which the "
                         "full, new or quarter moon falls.")
    upo_place = st.radio("Computed for", ["colombo", "local"], key="upo_place", horizontal=True,
                         format_func=lambda k: {"colombo": "Sri Lanka", "local": "Your place"}[k])
    official = st.toggle("Use Sri Lanka's official poya dates (2003-2027)", value=True, key="official",
                         disabled=upo_place != "colombo")
    thai_variant = st.selectbox("Thai lunar calendar of", list(cv.THAI_VARIANTS), key="thai_variant",
                                format_func=lambda k: cv.THAI_VARIANTS[k])

    st.subheader("Mahayana")
    ea_variant = st.selectbox("East Asian lunar calendar of", list(ea.VARIANTS), key="ea_variant",
                              format_func=lambda k: ea.VARIANTS[k],
                              help="Each country computes the calendar for its own meridian, so a new moon near "
                                   "midnight can start the month a day apart (Vietnam's New Year of 1985 was a "
                                   "month before China's).")
    veg = st.selectbox("Vegetarian days each lunar month", list(cv.VEG), key="veg", format_func=lambda k: cv.VEG[k])
    terms = st.toggle("Show the 24 solar terms", value=False, key="terms")
    jp_sect = st.selectbox("Japanese school's own days", list(fv.JP_SECTS), key="jp_sect",
                           format_func=lambda k: fv.JP_SECTS[k])
    obon = st.selectbox("Obon", list(jc.OBON), key="obon", format_func=lambda k: jc.OBON[k])

    st.subheader("Vajrayana")
    tib_version = st.radio("Tibetan calendar", list(cv.TIB_VERSIONS), key="tib_version",
                           format_func=lambda k: cv.TIB_VERSIONS[k])
    tib_school = st.selectbox("School's own days", list(cv.TIB_SCHOOLS), key="tib_school",
                              format_func=lambda k: cv.TIB_SCHOOLS[k])

    st.subheader("Shown in the calendar")
    o_upo = st.toggle("Moon days (uposatha, wan phra, u-bok nei)", value=True, key="o_upo")
    o_monthly = st.toggle("Monthly observances (Tibetan 8th, 10th, 15th, 25th, 30th; Korean 18th and 24th)",
                          value=True, key="o_monthly")
    o_newyear = st.toggle("Sinhala New Year (the Sun's entry into sidereal Aries)", value=True, key="o_newyear")
    navayana = st.toggle("Ambedkar's dates (Navayana)", value=False, key="navayana")

dk.desktop_controls(st)

# ---------------------------------------------------------------------------------------------- build the views
today = datetime.now(ZoneInfo(place["tz"])).date()
opts = {"uposatha": o_upo, "monthly": o_monthly, "new_year": o_newyear, "veg": veg, "terms": terms,
        "jp_sect": jp_sect, "tib_school": tib_school, "navayana": navayana}
try:
    t_cal = make_theravada(None if upo_place == "colombo" else place, rule, official and upo_place == "colombo")
except sky_engine.EphemerisMissing:
    t_cal = make_theravada(None, rule, True)
views = {
    cv.THERAVADA: cv.View(cv.THERAVADA, t_cal, opts),
    cv.THAI: cv.View(cv.THAI, thai_cal(thai_variant), opts),
    cv.MYANMAR: cv.View(cv.MYANMAR, myanmar_cal(), opts),
    cv.EASTASIAN: cv.View(cv.EASTASIAN, ea_cal(ea_variant), opts),
    cv.JAPANESE: cv.View(cv.JAPANESE, japanese_cal(obon), opts),
    cv.TIBETAN: cv.View(cv.TIBETAN, tibetan_cal(tib_version), opts),
}
ctx = {
    "place": place, "school": school, "today": today, "views": views, "view": views[cal_key], "opts": opts,
    "make_theravada": make_theravada, "make_thai": thai_cal, "make_ea": ea_cal, "make_tibetan": tibetan_cal,
}

try:
    RENDER[page](ctx)
except sky_engine.EphemerisMissing as _exc:   # hosted copy whose first download of de440s.bsp failed
    st.warning(f"This page needs the NASA JPL astronomy file de440s.bsp, which is not available: {_exc} "
               "The page will work once the file can be downloaded or is put into the 'ephem' folder.")

st.html("<div class='up-frieze' role='presentation' style='margin-top:1.2rem'></div>"
        "<div class='up-muted' style='font-size:.8rem'>Astronomy: NASA JPL DE440s via Skyfield. The calendars are "
        "models of each community's reckoning; temples and almanacs announce the days actually kept, so follow "
        "your own community for the dates you observe.</div>")
