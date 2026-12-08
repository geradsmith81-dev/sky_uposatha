"""One interface over the six calendars, used by the pages, and the defaults of the three schools.

Calendars (keys):
  theravada   the Sri Lankan (Sinhala) uposatha calendar, from JPL: poya days and month names
  thai        the Thai lunar calendar (Thailand; Laos and Cambodia as variants)
  myanmar     the Myanmar arithmetic calendar
  eastasian   the East Asian lunisolar calendar from JPL (China, Korea, Vietnam, Japan's old calendar)
  japanese    Japan's Buddhist year on the Gregorian calendar
  tibetan     the Tibetan Kalacakra calendar (Phugpa or Tsurphu)
"""
from __future__ import annotations

import zlib
from dataclasses import dataclass, field
from datetime import date, timedelta

import eastasian_calendar as ea
import festivals as fv
import japanese_calendar as jc
import myanmar_calendar as mc
import thai_calendar as thc
import theravada_calendar as tv
import tibetan_calendar as tib
from sharedcore import ics

THERAVADA, THAI, MYANMAR, EASTASIAN, JAPANESE, TIBETAN = "theravada", "thai", "myanmar", "eastasian", "japanese", "tibetan"
ALL = [THERAVADA, THAI, MYANMAR, EASTASIAN, JAPANESE, TIBETAN]

NAME = {THERAVADA: "Sinhala poya", THAI: "Thai lunar", MYANMAR: "Myanmar", EASTASIAN: "East Asian lunar",
        JAPANESE: "Japanese", TIBETAN: "Tibetan"}
NATIVE = {THERAVADA: ("පෝය දින දර්ශනය", "si"), THAI: ("ปฏิทินจันทรคติ", "th"), MYANMAR: ("မြန်မာ ပြက္ခဒိန်", "my"),
          EASTASIAN: ("农历", "zh"), JAPANESE: ("仏教行事暦", "ja"), TIBETAN: ("བོད་ཀྱི་ལོ་ཐོ།", "bo")}
HELP = {
    THERAVADA: "Sri Lanka's uposatha calendar, computed from NASA JPL: the full-moon poya days named for the lunar "
               "months (Vesak, Poson, Esala...), the 8th-day and new-moon uposatha days, and extra (adhi) months "
               "from the Sun's sidereal signs. Official poya dates are used for 2003-2027.",
    THAI: "The Thai lunar calendar of the Buddhist holy days (Makha, Visakha and Asanha Bucha, the rains "
          "retreat, Wan Phra), with Lao and Khmer variants. Arithmetic, by year type, for 1914-2157.",
    MYANMAR: "The Myanmar calendar: lunar months with watat (intercalary) years, Thingyan and the uposatha "
             "days. Arithmetic, after Yan Naing Aye's reconstruction of the official rules.",
    EASTASIAN: "The Chinese, Korean and Vietnamese lunar calendar, computed from NASA JPL new moons and solar "
               "terms at each country's meridian: the days of buddhas and bodhisattvas, Ullambana and the "
               "Buddha's birthday.",
    JAPANESE: "Japanese temples keep most festivals on the Gregorian date (since 1873): Nehan-e, Hanamatsuri, "
              "Obon, Jodo-e; the Higan weeks are fixed from the JPL equinoxes.",
    TIBETAN: "The Kalacakra calendar of Tibet, Bhutan and Mongolia, computed as the almanac-makers do: Phugpa "
             "(Gelug, Nyingma, Sakya) or Tsurphu (Karma Kagyu), with skipped and doubled days and leap months.",
}

SCHOOLS = ["theravada", "mahayana", "vajrayana"]
SCHOOL_NAME = {"theravada": ("Theravada", "Theravāda"), "mahayana": ("Mahayana", "大乘"),
               "vajrayana": ("Vajrayana", "རྡོ་རྗེ་ཐེག་པ།")}
SCHOOL_LANG = {"theravada": "pi", "mahayana": "zh", "vajrayana": "bo"}
DEFAULTS = {"theravada": THERAVADA, "mahayana": EASTASIAN, "vajrayana": TIBETAN}

THAI_VARIANTS = {"thai": "Thailand", "lao": "Laos", "khmer": "Cambodia (Khmer)"}
TIB_VERSIONS = {"phugpa": "Phugpa (Gelug, Nyingma, Sakya; Men-Tsee-Khang)", "tsurphu": "Tsurphu (Karma Kagyu)"}
TIB_SCHOOLS = {"all": "All schools", "gelug": "Gelug (adds Monlam and Ganden Ngamcho)", "other": "Other schools"}
VEG = {"none": "None", "two": "1st and 15th", "six": "Six days", "ten": "Ten days"}

DIGITS = {"th": "๐๑๒๓๔๕๖๗๘๙", "my": "၀၁၂၃၄၅၆၇၈၉", "bo": "༠༡༢༣༤༥༦༧༨༩", "lo": "໐໑໒໓໔໕໖໗໘໙", "km": "០១២៣៤៥៦៧៨៩"}


def digits(n: int, lang: str) -> str:
    t = DIGITS.get(lang)
    return "".join(t[int(c)] if (t and c.isdigit()) else c for c in str(n))


@dataclass
class MonthInfo:
    start: date
    length: int
    title: str
    native: str
    lang: str
    sub: str = ""
    shade: bool = False           # a month of special note (the rains retreat, Saga Dawa)

    @property
    def end(self) -> date:
        return self.start + timedelta(days=self.length - 1)


@dataclass
class DayInfo:
    corner: str                   # short label for the month grid (native digits)
    corner_lang: str
    text: str                     # full date in English
    native: str = ""
    lang: str = ""
    flag: str = ""                # 'skipped' / 'extra' notes (Tibetan) etc.


@dataclass
class View:
    key: str
    cal: object
    opts: dict = field(default_factory=dict)
    detail: str = ""

    # ---------------------------------------------------------------------------- naming
    @property
    def name(self) -> str:
        if self.key == THAI:
            return {"thai": "Thai lunar", "lao": "Lao lunar", "khmer": "Khmer lunar"}[self.cal.variant]
        if self.key == EASTASIAN:
            return {"china": "Chinese lunar", "korea": "Korean lunar", "vietnam": "Vietnamese lunar",
                    "japan": "Japanese old calendar"}[self.cal.variant]
        if self.key == TIBETAN:
            return f"Tibetan ({tib.NAME[self.cal.version]})"
        return NAME[self.key]

    @property
    def native_name(self) -> tuple[str, str]:
        if self.key == EASTASIAN:
            return {"china": ("农历", "zh"), "korea": ("음력", "ko"), "vietnam": ("Âm lịch", "vi"),
                    "japan": ("旧暦", "ja")}[self.cal.variant]
        if self.key == THAI:
            return {"thai": ("ปฏิทินจันทรคติไทย", "th"), "lao": ("ປະຕິທິນຈັນທະຄະຕິ", "lo"),
                    "khmer": ("ច័ន្ទគតិ", "km")}[self.cal.variant]
        return NATIVE[self.key]

    @property
    def lang(self) -> str:
        return self.native_name[1]

    @property
    def first_day(self) -> date:
        return self.cal.first_day

    @property
    def last_day(self) -> date:
        return self.cal.last_day

    def covers(self, d: date) -> bool:
        return self.cal.covers(d)

    # ---------------------------------------------------------------------------- months
    def month(self, d: date) -> MonthInfo:
        k = self.key
        if k == THERAVADA:
            m = self.cal._month(d)
            en, si = m.sinhala
            be = self.cal.buddhist_era(m.days[15])
            return MonthInfo(m.start, m.length, f"{en} ({m.pali})", si, "si",
                             f"Buddhist Era {be} · full moon {m.days[15]:%d %b %Y}",
                             shade=m.sign in (3, 4, 5) and not m.adhi)
        if k == THAI:
            rec = self.cal.month_of(d)
            en, th = thc.SECOND_EIGHTH if rec["leap"] else thc.MONTHS[rec["month"]]
            y = rec["year"]
            yt = thc.year_type(y)
            return MonthInfo(rec["start"], rec["length"], f"{en} (month {rec['month']}{', second' if rec['leap'] else ''})",
                             th, self.lang, f"lunar year {y} · B.E. {y + 543} · {thc.YEAR_TYPES[yt][0]}",
                             shade=self._in_phansa_thai(rec))
        if k == MYANMAR:
            rec = self.cal.month_of(d)
            m = self.cal.from_gregorian(d)
            en, my = m.month_name
            return MonthInfo(rec["start"], rec["length"], en, my, "my",
                             f"{m.my} ME · Sasana {m.sasana_year} · {mc.YEAR_TYPES[m.myt]}",
                             shade=m.mm in (4, 5, 6) or (m.mm == 7 and m.md <= 15))
        if k == EASTASIAN:
            rec = self.cal.month_of(d)
            pin, han, animal = ea.sexagenary(rec["year"])
            zh = ("闰" if rec["leap"] else "") + ea.MONTH_ZH[rec["month"]]
            return MonthInfo(rec["start"], rec["length"],
                             f"{'Leap ' if rec['leap'] else ''}month {rec['month']}", zh, "zh",
                             f"{pin} ({animal}) year {han} · Buddhist Era {rec['year'] + 544}"
                             f" · {rec['length']} days ({'big' if rec['length'] == 30 else 'small'} month)",
                             shade=self.cal.variant in ("china", "vietnam") and rec["month"] in (4, 5, 6, 7) and not
                             (rec["month"] == 4 and False))
        if k == JAPANESE:
            rec = self.cal.month_of(d)
            en, ja, n = jc.era(rec["start"])
            return MonthInfo(rec["start"], rec["length"], f"{rec['start']:%B}", jc.MONTHS_JA[rec["month"]], "ja",
                             f"{en} {n} · {ja}{n}年")
        if k == TIBETAN:
            t = self.cal.from_gregorian(d)
            rec = self.cal._month_record(t.n)
            wy, bo = tib.MONTHS_BO[t.month]
            yn, ybo = tib.year_name(t.year)
            return MonthInfo(rec["start"], rec["length"],
                             f"{'Leap ' if t.leap_month else ''}month {t.month} ({wy}, {tib.MONTHS_SKT[t.month]})",
                             bo, "bo", f"{yn} year ({ybo}) · royal year {t.rabjung_year}",
                             shade=t.month == 4 and not t.leap_month)
        raise ValueError(k)

    def _in_phansa_thai(self, rec) -> bool:
        y = rec["year"]
        m8, second = self.cal.holy_month(y, 8)
        if rec["month"] in (9, 10):
            return True
        if rec["month"] == 11:
            return True
        return rec["month"] == 8 and rec["leap"] == second

    # ---------------------------------------------------------------------------- days
    def day(self, d: date) -> DayInfo:
        k = self.key
        if not self.covers(d):
            return DayInfo("", "", "outside the range of this calendar")
        if k == THERAVADA:
            info = self.cal.from_gregorian(d)
            m = info["month"]
            en, si = m.sinhala
            half = "bright half (waxing)" if info["bright"] else "dark half (waning)"
            text = f"{en} month, day {info['fortnight_day']} of the {half}"
            if info["uposatha"]:
                text += f" · {tv.UPOSATHA[info['uposatha']][0]}"
            return DayInfo(str(info["fortnight_day"]) + ("" if info["bright"] else "ᵈ"), "", text,
                           f"{si} {'පුර' if info['bright'] else 'අව'} {info['fortnight_day']}", "si")
        if k == THAI:
            t = self.cal.from_gregorian(d)
            en, th = thc.SECOND_EIGHTH if t["second_eighth"] else thc.MONTHS[t["month"]]
            wx = thc.WAXING if t["waxing"] else thc.WANING
            lang = self.lang
            nat = f"{wx[1]} {digits(t['fortnight_day'], lang)} ค่ำ {th}" if lang == "th" else ""
            return DayInfo(digits(t["fortnight_day"], lang) + ("" if t["waxing"] else "ᵈ"), lang,
                           f"{wx[0]} {t['fortnight_day']}, {en}", nat, lang)
        if k == MYANMAR:
            m = self.cal.from_gregorian(d)
            en, my = m.month_name
            ph = m.phase
            if ph in (1, 3):
                nat = f"{my} {mc.PHASES[ph][1]}"
                text = f"{en} {mc.PHASES[ph][0]}"
            else:
                nat = f"{my} {mc.PHASES[ph][1]} {digits(m.fortnight_day, 'my')} ရက်"
                text = f"{en} {mc.PHASES[ph][0]} {m.fortnight_day}"
            return DayInfo(digits(m.fortnight_day, "my") + ("" if ph < 2 else "ᵈ"), "my", text + f", {m.my} ME", nat, "my")
        if k == EASTASIAN:
            ld = self.cal.from_gregorian(d)
            return DayInfo(ea.DAY_ZH[ld.day - 1], "zh", f"{'leap ' if ld.leap else ''}month {ld.month}, day {ld.day}",
                           ld.zh, "zh")
        if k == JAPANESE:
            en, ja, n = jc.era(d)
            old = ea.calendar("japan").from_gregorian(d) if ea.calendar("japan").covers(d) else None
            return DayInfo("", "", f"{d.day} {d:%B} {en} {n}" + (f" · old calendar {old.month}/{old.day}" if old else ""),
                           f"{ja}{n}年{d.month}月{d.day}日", "ja")
        if k == TIBETAN:
            t = self.cal.from_gregorian(d)
            flag = "extra (repeated) day" if t.leap_day else ""
            nxt = self.cal.from_gregorian(d + timedelta(days=1))
            if nxt.n == t.n and nxt.day - t.day == 2:
                flag = (flag + "; " if flag else "") + f"day {t.day + 1} is skipped"
            wy, bo = tib.MONTHS_BO[t.month]
            return DayInfo(digits(t.day, "bo") + ("′" if t.leap_day else ""), "bo",
                           f"day {t.day}{' (extra)' if t.leap_day else ''}, {'leap ' if t.leap_month else ''}month {t.month}",
                           f"{bo} ཚེས་{digits(t.day, 'bo')}", "bo", flag)
        raise ValueError(k)

    def year_text(self, d: date) -> str:
        k = self.key
        if k == THERAVADA:
            return f"Buddhist Era {self.cal.buddhist_era(d)} (Sri Lankan reckoning, from Vesak)"
        if k == THAI:
            return f"B.E. {d.year + 543} (Thai civil year from 1 January)"
        if k == MYANMAR:
            m = self.cal.from_gregorian(d)
            return f"Myanmar year {m.my} ME · Sasana year {m.sasana_year}"
        if k == EASTASIAN:
            ld = self.cal.from_gregorian(d)
            pin, han, animal = ea.sexagenary(ld.year)
            return f"{pin} {han} ({animal}) year · Buddhist Era {ld.year + 544}"
        if k == JAPANESE:
            en, ja, n = jc.era(d)
            return f"{en} {n} ({ja}{n}年)"
        if k == TIBETAN:
            t = self.cal.from_gregorian(d)
            yn, ybo = tib.year_name(t.year)
            return f"{yn} year ({ybo}) · royal year {t.rabjung_year}"
        return ""

    # ---------------------------------------------------------------------------- holy days
    def observances(self, start: date, end: date) -> list:
        k, o = self.key, self.opts
        if k == THERAVADA:
            out = fv.theravada(self.cal, start, end, o)
        elif k == THAI:
            out = fv.thai(self.cal, start, end, o)
        elif k == MYANMAR:
            out = fv.myanmar(self.cal, start, end, o)
        elif k == EASTASIAN:
            out = fv.eastasian(self.cal, start, end, o)
        elif k == JAPANESE:
            out = fv.japanese(self.cal, start, end, o)
        else:
            out = fv.tibetan(self.cal, start, end, o)
        if o.get("navayana"):
            out = sorted(out + fv.navayana(start, end), key=lambda x: x.date)
        return out

    def on_days(self, start: date, end: date) -> dict:
        """{date: [Obs]} with multi-day festivals listed on each of their days."""
        out = {}
        for ob in self.observances(start, end):
            for i in range(ob.days):
                d = ob.date + timedelta(days=i)
                if start <= d <= end:
                    out.setdefault(d, []).append(ob)
        return out


# ---------------------------------------------------------------------------------------------- export
def to_ics(obs: list, calname: str) -> str:
    """All-day iCalendar events for the holy days (multi-day festivals span their days)."""
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Sky Uposatha//Buddhist calendar//EN",
             "CALSCALE:GREGORIAN", ics.text_prop("X-WR-CALNAME", calname)]
    stamp = date.today().strftime("%Y%m%dT000000Z")
    for h in obs:
        slug = "".join(c for c in h.key.lower() if c.isalnum())[:40]
        desc = calname + (f". {h.note}" if h.note else "")
        if h.native:
            desc = f"{h.native}. " + desc
        lines += ["BEGIN:VEVENT",
                  f"UID:{h.date:%Y%m%d}-{slug}-{zlib.crc32(calname.encode('utf-8')):08x}@sky-uposatha",
                  f"DTSTAMP:{stamp}",
                  f"DTSTART;VALUE=DATE:{h.date:%Y%m%d}",
                  f"DTEND;VALUE=DATE:{(h.date + timedelta(days=h.days)):%Y%m%d}",
                  ics.text_prop("SUMMARY", h.name),
                  ics.text_prop("DESCRIPTION", desc),
                  "TRANSP:TRANSPARENT", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return ics.serialize(lines)
