"""Place search (GeoNames cities with 15,000+ people, via geonamescache) with time zones, and preset places
of the Buddhist world."""
from __future__ import annotations

import unicodedata
from functools import lru_cache

PRESETS = [
    {"name": "Bodh Gaya", "country": "IN", "lat": 24.6961, "lon": 84.9914, "tz": "Asia/Kolkata"},
    {"name": "Lumbini", "country": "NP", "lat": 27.4833, "lon": 83.2767, "tz": "Asia/Kathmandu"},
    {"name": "Sarnath", "country": "IN", "lat": 25.3811, "lon": 83.0214, "tz": "Asia/Kolkata"},
    {"name": "Colombo", "country": "LK", "lat": 6.9271, "lon": 79.8612, "tz": "Asia/Colombo"},
    {"name": "Kandy", "country": "LK", "lat": 7.2936, "lon": 80.6413, "tz": "Asia/Colombo"},
    {"name": "Bangkok", "country": "TH", "lat": 13.7563, "lon": 100.5018, "tz": "Asia/Bangkok"},
    {"name": "Chiang Mai", "country": "TH", "lat": 18.7883, "lon": 98.9853, "tz": "Asia/Bangkok"},
    {"name": "Vientiane", "country": "LA", "lat": 17.9757, "lon": 102.6331, "tz": "Asia/Vientiane"},
    {"name": "Phnom Penh", "country": "KH", "lat": 11.5564, "lon": 104.9282, "tz": "Asia/Phnom_Penh"},
    {"name": "Yangon", "country": "MM", "lat": 16.8409, "lon": 96.1735, "tz": "Asia/Yangon"},
    {"name": "Mandalay", "country": "MM", "lat": 21.9588, "lon": 96.0891, "tz": "Asia/Yangon"},
    {"name": "Lhasa", "country": "CN", "lat": 29.6525, "lon": 91.1721, "tz": "Asia/Shanghai"},
    {"name": "Dharamsala", "country": "IN", "lat": 32.2190, "lon": 76.3234, "tz": "Asia/Kolkata"},
    {"name": "Thimphu", "country": "BT", "lat": 27.4728, "lon": 89.6390, "tz": "Asia/Thimphu"},
    {"name": "Kathmandu", "country": "NP", "lat": 27.7172, "lon": 85.3240, "tz": "Asia/Kathmandu"},
    {"name": "Ulaanbaatar", "country": "MN", "lat": 47.8864, "lon": 106.9057, "tz": "Asia/Ulaanbaatar"},
    {"name": "Beijing", "country": "CN", "lat": 39.9042, "lon": 116.4074, "tz": "Asia/Shanghai"},
    {"name": "Taipei", "country": "TW", "lat": 25.0330, "lon": 121.5654, "tz": "Asia/Taipei"},
    {"name": "Hong Kong", "country": "HK", "lat": 22.3193, "lon": 114.1694, "tz": "Asia/Hong_Kong"},
    {"name": "Singapore", "country": "SG", "lat": 1.3521, "lon": 103.8198, "tz": "Asia/Singapore"},
    {"name": "Seoul", "country": "KR", "lat": 37.5665, "lon": 126.9780, "tz": "Asia/Seoul"},
    {"name": "Hanoi", "country": "VN", "lat": 21.0278, "lon": 105.8342, "tz": "Asia/Ho_Chi_Minh"},
    {"name": "Kyoto", "country": "JP", "lat": 35.0116, "lon": 135.7681, "tz": "Asia/Tokyo"},
    {"name": "Tokyo", "country": "JP", "lat": 35.6762, "lon": 139.6503, "tz": "Asia/Tokyo"},
    {"name": "Nagpur", "country": "IN", "lat": 21.1458, "lon": 79.0882, "tz": "Asia/Kolkata"},
    {"name": "London", "country": "GB", "lat": 51.5074, "lon": -0.1278, "tz": "Europe/London"},
    {"name": "New York", "country": "US", "lat": 40.7128, "lon": -74.0060, "tz": "America/New_York"},
    {"name": "Los Angeles", "country": "US", "lat": 34.0522, "lon": -118.2437, "tz": "America/Los_Angeles"},
]


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if not unicodedata.combining(c)).lower().strip()


@lru_cache(maxsize=1)
def _cities() -> list[dict]:
    try:
        import geonamescache
    except ImportError:
        return []
    gc = geonamescache.GeonamesCache()
    countries = gc.get_countries()
    states = gc.get_us_states()
    out = []
    for c in gc.get_cities().values():
        cc = c["countrycode"]
        region = states.get(c.get("admin1code", ""), {}).get("name", "") if cc == "US" else ""
        out.append({"name": c["name"], "country": cc,
                    "country_name": countries.get(cc, {}).get("name", cc), "region": region,
                    "lat": float(c["latitude"]), "lon": float(c["longitude"]), "tz": c["timezone"],
                    "pop": int(c["population"]), "key": _norm(c["name"]),
                    "alt": "|" + "|".join(_norm(a) for a in c.get("alternatenames", []) if a) + "|"})
    out.sort(key=lambda r: -r["pop"])
    return out


def search(query: str, limit: int = 12) -> list[dict]:
    """Exact name matches first, then alternate names, then prefixes; larger cities first."""
    q = _norm(query)
    if not q:
        return []
    cities = _cities()
    exact = [c for c in cities if c["key"] == q]
    alt = [c for c in cities if c["key"] != q and f"|{q}|" in c["alt"]]
    pref = [c for c in cities if c["key"] != q and c["key"].startswith(q) and f"|{q}|" not in c["alt"]]
    seen, out = set(), []
    for c in exact + alt + pref:
        k = (c["name"], c["country"], round(c["lat"], 2))
        if k not in seen:
            seen.add(k)
            out.append(c)
        if len(out) >= limit:
            break
    return out


def label(p: dict) -> str:
    parts = [p["name"]]
    if p.get("region"):
        parts.append(p["region"])
    parts.append(p.get("country_name") or p.get("country", ""))
    return ", ".join(x for x in parts if x)
