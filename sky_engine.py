"""
Astronomy from NASA JPL's DE440s planetary ephemeris (via Skyfield).

* new moons (true geocentric conjunction in ecliptic longitude of date)
* equinoxes and solstices
* sunrise and sunset for any place (prayer times are in prayer_times.py)
* the 24 solar terms (the Sun's apparent tropical longitude in steps of 15 degrees), used by the
  East Asian lunisolar calendar
* the Sun's entry into each sidereal sign (sankranti), with the "true Citra" ayanamsa: the star Spica
  (Citra) held at sidereal longitude 180 degrees, as in the Lahiri (Chitrapaksha) convention
* all four phases of the Moon, used for the uposatha days

Taken over from Sky Taqwim (sky_engine.py, itself from Sky Luach, checked against JPL Horizons). Changes:
the crescent-visibility code was removed and solar terms, sidereal ingresses and a precomputed event
table (data/sky_events.csv.gz, built by tools/build_tables.py) were added.

DE440s covers 1849-12-26 .. 2150-01-22. If the larger de440.bsp (1550-2650) is placed in
ephem/, it is used instead.
"""
from __future__ import annotations

import os
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache

import numpy as np
import pandas as pd
from skyfield import almanac
from skyfield.api import Loader, wgs84

HERE = os.path.dirname(os.path.abspath(__file__))
EPHEM_DIR = os.path.join(HERE, "ephem")

DATA_DIR = os.path.join(HERE, "data")
EVENTS_FILE = os.path.join(DATA_DIR, "sky_events.csv.gz")
# Bodh Gaya, the Mahabodhi Temple: the starting place when nothing else is known
BODH_GAYA = {"name": "Bodh Gaya", "lat": 24.6961, "lon": 84.9914, "elev": 111.0, "tz": "Asia/Kolkata"}


class EphemerisMissing(RuntimeError):
    pass


@lru_cache(maxsize=1)
def load():
    """Return (timescale, ephemeris, filename). Prefers de440.bsp if present, else de440s.bsp,
    downloading de440s.bsp from JPL if neither file is there.

    The files shipped in ephem/ are used first. On the desktop copy a download (only needed if the
    shipped file is missing) goes to the per-user folder that tools/launch.py names in
    SKYUPOSATHA_EPHEM_CACHE (%LOCALAPPDATA%\\SkyUposatha\\cache\\ephem), never into the program folder.
    The hosted copy has no such variable and downloads into ephem/."""
    cache = os.environ.get("SKYUPOSATHA_EPHEM_CACHE") or ""
    folders = [EPHEM_DIR] + ([cache] if cache else [])
    for folder in folders:
        for name in ("de440.bsp", "de440s.bsp"):
            if os.path.exists(os.path.join(folder, name)):
                loader = Loader(folder, verbose=False)
                return loader.timescale(builtin=True), loader(name), name
    target = cache or EPHEM_DIR
    try:
        os.makedirs(target, exist_ok=True)
        loader = Loader(target, verbose=False)
        url = "https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp"
        loader.download(url, filename="de440s.bsp")
        return loader.timescale(builtin=True), loader("de440s.bsp"), "de440s.bsp"
    except Exception as exc:  # pragma: no cover - network failure
        raise EphemerisMissing(
            "The JPL ephemeris file de440s.bsp is missing and could not be downloaded "
            f"({exc}). Put de440s.bsp into the 'ephem' folder.") from exc


def ephemeris_range() -> tuple[date, date]:
    ts, eph, name = load()
    seg = eph.segments[0].spk_segment
    t0 = ts.tdb_jd(seg.start_jd)
    t1 = ts.tdb_jd(seg.end_jd)
    return t0.utc_datetime().date() + timedelta(days=1), t1.utc_datetime().date() - timedelta(days=1)


def bodies():
    ts, eph, _ = load()
    return ts, eph, eph["earth"], eph["sun"], eph["moon"]


# ----------------------------------------------------------------------------------------------
# events
# ----------------------------------------------------------------------------------------------
def _clamp_dates(start: date, end: date) -> tuple[date, date]:
    lo, hi = ephemeris_range()
    return max(start, lo), min(end, hi)


def new_moons(start: date, end: date) -> list[datetime]:
    """UTC datetimes of true new moons (conjunctions) between start and end."""
    ts, eph, *_ = bodies()
    start, end = _clamp_dates(start, end)
    t0 = ts.utc(start.year, start.month, start.day)
    t1 = ts.utc(end.year, end.month, end.day)
    t, y = almanac.find_discrete(t0, t1, almanac.moon_phases(eph))
    return [ti.utc_datetime() for ti, yi in zip(t, y) if yi == 0]


def moon_phase_events(start: date, end: date) -> list[tuple[datetime, int]]:
    """(UTC datetime, phase) with phase 0 new, 1 first quarter, 2 full, 3 last quarter."""
    ts, eph, *_ = bodies()
    start, end = _clamp_dates(start, end)
    t, y = almanac.find_discrete(ts.utc(start.year, start.month, start.day),
                                 ts.utc(end.year, end.month, end.day), almanac.moon_phases(eph))
    return [(ti.utc_datetime(), int(yi)) for ti, yi in zip(t, y)]


SEASON_NAMES = ["March equinox", "June solstice", "September equinox", "December solstice"]


def seasons(start: date, end: date) -> list[tuple[datetime, int]]:
    """(UTC datetime, k) with k 0=March equinox, 1=June solstice, 2=Sept equinox, 3=Dec solstice."""
    ts, eph, *_ = bodies()
    start, end = _clamp_dates(start, end)
    t, y = almanac.find_discrete(ts.utc(start.year, start.month, start.day),
                                 ts.utc(end.year, end.month, end.day), almanac.seasons(eph))
    return [(ti.utc_datetime(), int(yi)) for ti, yi in zip(t, y)]


def moon_illumination(when_utc: list[datetime]) -> np.ndarray:
    """Illuminated fraction of the Moon (geocentric) at the given UTC datetimes."""
    ts, eph, earth, sun, moon = bodies()
    t = ts.from_datetimes(when_utc)
    return almanac.fraction_illuminated(eph, "moon", t)


def moon_elongation(when_utc: list[datetime]) -> np.ndarray:
    """Moon minus Sun apparent ecliptic longitude, 0..360 deg (0 new, 180 full)."""
    ts, eph, earth, sun, moon = bodies()
    t = ts.from_datetimes(when_utc)
    e = earth.at(t)
    _, ls, _ = e.observe(sun).apparent().frame_latlon(_ecliptic_of_date())
    _, lm, _ = e.observe(moon).apparent().frame_latlon(_ecliptic_of_date())
    return (lm.degrees - ls.degrees) % 360.0


def _ecliptic_of_date():
    from skyfield.framelib import ecliptic_frame
    return ecliptic_frame


# ----------------------------------------------------------------------------------------------
# sunrise / sunset for a place
# ----------------------------------------------------------------------------------------------
def _observer(lat, lon, elev=0.0):
    return wgs84.latlon(lat, lon, elevation_m=elev)


def sun_events(lat: float, lon: float, start_utc: datetime, end_utc: datetime,
               horizon: float = -0.8333, elev: float = 0.0) -> tuple[list[datetime], list[datetime]]:
    """Sunrises and sunsets (UTC) with the Sun's centre at `horizon` degrees
    (-0.8333 = upper limb on a sea-level horizon with standard refraction)."""
    ts, eph, earth, sun, moon = bodies()
    obs = earth + _observer(lat, lon, elev)
    t0, t1 = ts.from_datetime(start_utc), ts.from_datetime(end_utc)
    tr, yr = almanac.find_risings(obs, sun, t0, t1, horizon_degrees=horizon)
    tsun, ys = almanac.find_settings(obs, sun, t0, t1, horizon_degrees=horizon)
    rises = [t.utc_datetime() for t, ok in zip(tr, yr) if ok]
    sets = [t.utc_datetime() for t, ok in zip(tsun, ys) if ok]
    return rises, sets


def sunset_on(place: dict, d: date) -> datetime | None:
    """Local sunset (tz-aware) on the civil date d at `place` (None in polar day or night)."""
    from zoneinfo import ZoneInfo
    tz = ZoneInfo(place["tz"])
    start = datetime(d.year, d.month, d.day, tzinfo=tz).astimezone(timezone.utc)
    _, sets = sun_events(place["lat"], place["lon"], start, start + timedelta(days=1))
    sets = [s.astimezone(tz) for s in sets if s.astimezone(tz).date() == d]
    return sets[-1] if sets else None


# ----------------------------------------------------------------------------------------------
# solar terms, sidereal ingresses, and the event table
# ----------------------------------------------------------------------------------------------
# Spica (alpha Virginis, HIP 65474), Hipparcos 2007 (van Leeuwen): ICRS position, proper motion, parallax
SPICA = dict(ra_hours=13 + 25 / 60 + 11.5794 / 3600, dec_degrees=-(11 + 9 / 60 + 40.759 / 3600),
             ra_mas_per_year=-42.35, dec_mas_per_year=-30.67, parallax_mas=13.06)


def _sun_lon(t):
    """The Sun's apparent geocentric longitude, ecliptic and equinox of date, degrees."""
    ts, eph, earth, sun, moon = bodies()
    _, lon, _ = earth.at(t).observe(sun).apparent().frame_latlon(_ecliptic_of_date())
    return lon.degrees


def ayanamsa(t):
    """True-Citra ayanamsa (degrees): Spica's apparent ecliptic longitude of date minus 180."""
    from skyfield.api import Star
    ts, eph, earth, sun, moon = bodies()
    _, lon, _ = earth.at(t).observe(Star(**SPICA)).apparent().frame_latlon(_ecliptic_of_date())
    return (lon.degrees - 180.0) % 360.0


def solar_terms(start: date, end: date) -> list[tuple[datetime, int]]:
    """(UTC, k) when the Sun's apparent longitude reaches 15k degrees (k = 0..23; 0 = March equinox)."""
    ts, eph, *_ = bodies()
    start, end = _clamp_dates(start, end)

    def f(t):
        return (_sun_lon(t) // 15).astype(int)
    f.step_days = 7.0
    t, y = almanac.find_discrete(ts.utc(start.year, start.month, start.day), ts.utc(end.year, end.month, end.day), f)
    return [(ti.utc_datetime(), int(yi)) for ti, yi in zip(t, y)]


def sidereal_ingresses(start: date, end: date) -> list[tuple[datetime, int]]:
    """(UTC, r) when the Sun enters sidereal sign r (0 = Mesa/Aries .. 11 = Mina/Pisces), true-Citra ayanamsa."""
    ts, eph, *_ = bodies()
    start, end = _clamp_dates(start, end)

    def f(t):
        return (((_sun_lon(t) - ayanamsa(t)) % 360.0) // 30).astype(int)
    f.step_days = 14.0
    t, y = almanac.find_discrete(ts.utc(start.year, start.month, start.day), ts.utc(end.year, end.month, end.day), f)
    return [(ti.utc_datetime(), int(yi)) for ti, yi in zip(t, y)]


def tithi_midpoints(start: date, end: date) -> list[tuple[datetime, int]]:
    """(UTC, k): midpoints of lunar days 15 (elongation 174 deg, k = 15) and 30 (354 deg, k = 30). The
    midpoints of lunar days 8 and 23 are the quarter moons (90 and 270 deg), already among the phases."""
    ts, eph, *_ = bodies()
    start, end = _clamp_dates(start, end)

    def f(t):
        return (((moon_elongation_t(t) + 6.0) % 360.0) // 180).astype(int)
    f.step_days = 1.0
    t, y = almanac.find_discrete(ts.utc(start.year, start.month, start.day), ts.utc(end.year, end.month, end.day), f)
    return [(ti.utc_datetime(), 15 if yi == 1 else 30) for ti, yi in zip(t, y)]


def moon_elongation_t(t):
    """Moon minus Sun apparent ecliptic longitude (0..360 deg) at Skyfield time(s) t."""
    ts, eph, earth, sun, moon = bodies()
    e = earth.at(t)
    _, ls, _ = e.observe(sun).apparent().frame_latlon(_ecliptic_of_date())
    _, lm, _ = e.observe(moon).apparent().frame_latlon(_ecliptic_of_date())
    return (lm.degrees - ls.degrees) % 360.0


def build_events(start: date = date(1849, 12, 27), end: date = date(2150, 1, 21)) -> pd.DataFrame:
    """All moon phases, solar terms and sidereal ingresses in [start, end], written to data/sky_events.csv.gz.
    kind: 'phase' (code 0 new, 1 first quarter, 2 full, 3 last quarter), 'term' (code k, 15k deg tropical),
    'sankranti' (code r, sidereal sign entered), 'tithi_mid' (code 15 or 30, midpoint of that lunar day)."""
    rows = [(t, "phase", k) for t, k in moon_phase_events(start, end)]
    rows += [(t, "term", k) for t, k in solar_terms(start, end)]
    rows += [(t, "sankranti", k) for t, k in sidereal_ingresses(start, end)]
    rows += [(t, "tithi_mid", k) for t, k in tithi_midpoints(start, end)]
    df = pd.DataFrame(rows, columns=["utc", "kind", "code"]).sort_values("utc").reset_index(drop=True)
    df["utc"] = [t.strftime("%Y-%m-%dT%H:%M:%S") for t in df["utc"]]
    os.makedirs(DATA_DIR, exist_ok=True)
    df.to_csv(EVENTS_FILE, index=False, compression="gzip")
    return df


@lru_cache(maxsize=1)
def events() -> pd.DataFrame:
    """The precomputed event table (UTC datetimes, tz-aware)."""
    df = pd.read_csv(EVENTS_FILE)
    df["utc"] = pd.to_datetime(df["utc"], utc=True)
    return df


def event_list(kind: str, code: int | None = None) -> list[datetime]:
    df = events()
    sel = df[df["kind"] == kind] if code is None else df[(df["kind"] == kind) & (df["code"] == code)]
    return [t.to_pydatetime() for t in sel["utc"]]


def event_pairs(kind: str) -> list[tuple[datetime, int]]:
    df = events()
    sel = df[df["kind"] == kind]
    return [(t.to_pydatetime(), int(c)) for t, c in zip(sel["utc"], sel["code"])]


def sun_moon_now(when_utc: datetime) -> dict:
    """Tropical and sidereal solar longitude, elongation and illumination at an instant (for the Today page)."""
    ts, eph, earth, sun, moon = bodies()
    t = ts.from_datetime(when_utc)
    lon = float(_sun_lon(t))
    ay = float(ayanamsa(t))
    return {"sun_tropical": lon, "ayanamsa": ay, "sun_sidereal": (lon - ay) % 360.0,
            "elongation": float(moon_elongation([when_utc])[0]),
            "illumination": float(moon_illumination([when_utc])[0])}
