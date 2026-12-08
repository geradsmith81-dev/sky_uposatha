"""Colours, fonts and ornament for a theme drawn from early Indian Buddhist art (Sanchi, Bharhut, Amaravati,
2nd century BCE - 3rd century CE).

Palette: the buff sandstone of the Sanchi gateways, saffron and gold (the monks' robes and gilding), lotus pink
from the Amaravati medallions, pipal green, on a deep indigo night: the full-moon night of the uposatha. The
ornaments (Sanchi torana, the stupa railing, the Wheel of the Teaching, lotus roundels, the Bodhi leaf) are in
ornaments.py; like the early stupa reliefs they show the Buddha only by signs. The title is written in Brahmi,
the script of Ashoka's edicts: 𑀉𑀧𑁄𑀲𑀣 (uposatha).
The three school badges are styled alike on purpose: the app does not rank one school above another.

Every text colour has at least 7:1 contrast (WCAG AAA) on its background:
  text colour          BG       CARD    SIDEBAR   UPO_BG   RAINS_BG
  TEXT   #f7eedc     15.8:1    13.7:1   15.1:1    12.5:1   11.5:1
  MUTED  #dccfb6     11.9:1    10.3:1   11.3:1     9.4:1    8.6:1
  GOLD   #e9c46a     10.9:1     9.5:1   10.4:1     8.6:1    7.9:1
  LINK   #a9d8f0     12.0:1    10.4:1   11.4:1     9.5:1    8.7:1
  OBS    #c6e6a8     13.3:1    11.5:1   12.7:1    10.5:1    9.6:1
  chips (INK #0f1230 on pastel): 11.5 - 13.9:1; white on LAPIS (buttons) 9.2:1, on hover 11.5:1.
"""
import base64
import html
import os

import streamlit as st

import ornaments as orn

HERE = os.path.dirname(os.path.abspath(__file__))

BG = "#0f1230"          # indigo night
CARD = "#1a1f45"
SIDEBAR = "#131737"
UPO_BG = "#2a2350"      # an uposatha (moon) day in the month grid
RAINS_BG = "#123346"    # the months of the rains retreat
TEXT = "#f7eedc"        # ivory
MUTED = "#dccfb6"
GOLD = "#e9c46a"        # saffron gold
LINK = "#a9d8f0"
OBS = "#c6e6a8"         # pale pipal green: what is seen in the sky
INK = "#0f1230"
LAPIS = "#3a3f8f"       # buttons (white text)
HOVER = "#2b3470"
SANDSTONE = orn.SANDSTONE
SAFFRON = orn.SAFFRON
GOLD_DEEP = orn.GOLD_DEEP

CHIP = {"great": "#f0c96c", "poya": "#efd9a8", "uposatha": "#d8d4f4", "retreat": "#b8dfd2",
        "bodhisattva": "#f2c4d0", "teacher": "#dccbf0", "newyear": "#c8e6b4", "ancestors": "#cdd0db",
        "solar": "#f6caa3", "fast": "#e6ddb9", "monthly": "#cfe0f5", "folk": "#ecdfc8"}
KIND_LABEL = {"great": "Great festival", "poya": "Full-moon poya", "uposatha": "Uposatha (moon day)",
              "retreat": "Rains retreat and kathina", "bodhisattva": "Buddha or bodhisattva day",
              "teacher": "Teacher's day or memorial", "newyear": "New Year", "ancestors": "For the ancestors",
              "solar": "Solar term or Higan", "fast": "Vegetarian day", "monthly": "Monthly observance",
              "folk": "Festival of custom"}
SCHOOL_LABEL = {"theravada": ("Theravada", "थेरवाद", "hi"), "mahayana": ("Mahayana", "大乘", "zh"),
                "vajrayana": ("Vajrayana", "རྡོ་རྗེ་ཐེག་པ།", "bo")}

FONT_BRAHMI = "UpBrahmi-Regular.woff2"
SERIF = "'Palatino Linotype', Palatino, 'Book Antiqua', Georgia, 'Times New Roman', serif"
SCRIPTS = {
    "si": "'Noto Sans Sinhala', 'Iskoola Pota', 'Sinhala Sangam MN', 'Nirmala UI', sans-serif",
    "th": "'Noto Sans Thai', 'Leelawadee UI', 'Thonburi', 'Tahoma', sans-serif",
    "lo": "'Noto Sans Lao', 'Leelawadee UI', 'Lao Sangam MN', 'Lao UI', sans-serif",
    "km": "'Noto Sans Khmer', 'Khmer UI', 'Khmer Sangam MN', 'Leelawadee UI', sans-serif",
    "my": "'Noto Sans Myanmar', 'Myanmar Text', 'Myanmar Sangam MN', 'Padauk', sans-serif",
    "bo": "'Noto Serif Tibetan', 'Microsoft Himalaya', 'Kailasa', 'Jomolhari', 'Tibetan Machine Uni', serif",
    "zh": "'Noto Serif SC', 'Songti SC', 'SimSun', 'Microsoft YaHei', 'PingFang SC', serif",
    "ko": "'Noto Serif KR', 'Nanum Myeongjo', 'Batang', 'Malgun Gothic', 'Apple SD Gothic Neo', serif",
    "ja": "'Noto Serif JP', 'Yu Mincho', 'Hiragino Mincho ProN', 'MS Mincho', serif",
    "hi": "'Noto Sans Devanagari', 'Nirmala UI', 'Kohinoor Devanagari', 'Mangal', sans-serif",
    "mr": "'Noto Sans Devanagari', 'Nirmala UI', 'Kohinoor Devanagari', 'Mangal', sans-serif",
    "mn": SERIF, "vi": SERIF, "pi": SERIF,
}


def _font_face() -> str:
    path = os.path.join(HERE, "assets", "fonts", FONT_BRAHMI)
    try:
        with open(path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
    except OSError:
        return ""
    return (f"@font-face {{ font-family: 'UpBrahmi'; src: url(data:font/woff2;base64,{b64}) format('woff2'); "
            f"font-weight: 400; font-style: normal; font-display: swap; unicode-range: U+11000-1107F; }}")


FRIEZE = orn.data_uri(orn.vedika_tile_svg(34))
WHEEL = orn.data_uri(orn.dharmachakra_svg(40))
LOTUS_URI = orn.data_uri(orn.lotus_svg(40))
BRAHMI = "'UpBrahmi', 'Noto Sans Brahmi', 'Segoe UI Historic', sans-serif"
LANG_CSS = "\n".join(f".up-n:lang({k}) {{ font-family: {v}; }}" for k, v in SCRIPTS.items())

CSS = f"""
<style>
{_font_face()}
.block-container, [data-testid="stMainBlockContainer"] {{ padding-top: 4.6rem; }}
[data-testid="stAppViewContainer"] {{ background:
   radial-gradient(ellipse at 50% -12%, rgba(243,236,218,.16), rgba(0,0,0,0) 55%), {BG}; }}
[data-testid="stSidebar"] {{ background: {SIDEBAR}; border-right: 1px solid rgba(233,196,106,.30); }}
h1, h2, h3, h4 {{ font-family: {SERIF}; color: {GOLD}; }}
.up-head {{ display:flex; align-items:center; gap: 14px; margin: .4rem 0 .2rem 0; }}
.up-head svg {{ flex: 0 0 auto; }}
.up-title {{ font-family: {SERIF}; font-size: 2.05rem; font-weight: 700; color: {GOLD}; line-height:1.15; }}
.up-brahmi {{ font-family: {BRAHMI}; color: {SANDSTONE}; font-size: 1.7rem; margin-left: .4rem; letter-spacing: .04em; }}
.up-sub {{ color: {MUTED}; margin-bottom: 0.4rem; font-size: .95rem; }}
.up-frieze {{ height: 34px; background-image: url("{FRIEZE}"); background-repeat: repeat-x;
             background-size: auto 34px; margin: .25rem 0 .7rem 0; opacity: .95; }}
.up-n {{ color: {GOLD}; font-size: 1.04em; line-height: 1.5; unicode-bidi: isolate; }}
{LANG_CSS}
.up-n-big {{ font-size: 1.35rem; }}
.up-card {{ background: {CARD}; border: 1px solid {GOLD_DEEP}; outline: 1px solid rgba(233,196,106,.35);
           outline-offset: -5px; border-radius: 4px; padding: .95rem 1.15rem; margin-bottom: .8rem; color: {TEXT};
           max-width: 100%; box-sizing: border-box; overflow-wrap: break-word; }}
.up-card h3 {{ font-family: {SERIF}; color: {GOLD}; margin: 0 0 .4rem 0; font-size: 1.08rem; font-weight: 700;
              padding-left: 27px; background: url("{WHEEL}") no-repeat left center; background-size: 19px 19px; }}
.up-big {{ font-family: {SERIF}; font-size: 1.55rem; font-weight: 700; color: {TEXT}; line-height: 1.25; }}
.up-big .up-n {{ font-size: 1.3rem; font-weight: 400; }}
.up-muted {{ color: {MUTED}; font-size: .92rem; }}
.up-obs {{ color: {OBS}; }}
.up-grid {{ width: 100%; border-collapse: separate; border-spacing: 4px; table-layout: fixed; }}
.up-grid th {{ font-family: {SERIF}; color: {GOLD}; font-weight: 700; font-size: .9rem; padding: 2px 4px; text-align: left;
              border-bottom: 2px solid {GOLD_DEEP}; }}
.up-grid td {{ background: {CARD}; border-radius: 3px; vertical-align: top; padding: 5px 6px;
              height: 108px; color: {TEXT}; border: 1px solid rgba(169,122,44,.55); }}
.up-grid td.up-empty {{ background: transparent; border: none; }}
.up-grid td.up-rains {{ background: {RAINS_BG}; }}
.up-grid td.up-upo {{ background: {UPO_BG}; border-color: rgba(216,212,244,.75); }}
.up-grid td.up-today {{ border: 2px solid {GOLD}; }}
.up-civ {{ font-weight: 700; font-size: 1.05rem; color: {TEXT}; }}
.up-civm {{ font-size: .78rem; color: {MUTED}; margin-left: 3px; }}
.up-ld {{ float: right; text-align: right; font-size: 1.02rem; color: {GOLD}; line-height: 1.2; }}
.up-ld small {{ color: {MUTED}; font-size: .72rem; font-family: {SERIF}; display: block; }}
.up-chip {{ display: inline-block; color: {INK}; border-radius: 3px; padding: 1px 6px; margin: 2px 2px 0 0;
           font-size: .76rem; font-weight: 600; line-height: 1.45; border: 1px solid rgba(15,18,48,.35); }}
.up-chip .up-n {{ color: {INK}; font-weight: 500; font-size: .92rem; line-height: 1.2; }}
.up-line {{ font-size: .76rem; color: {MUTED}; display: block; margin-top: 2px; }}
.up-line b {{ color: {TEXT}; }}
.up-list {{ width: 100%; border-collapse: collapse; }}
.up-list td {{ border-bottom: 1px solid rgba(169,122,44,.45); padding: 7px 4px; vertical-align: top; color: {TEXT}; }}
.up-list td.up-upo {{ background: {UPO_BG}; }}
.up-list td.up-rains {{ background: {RAINS_BG}; }}
.up-list td.up-today {{ outline: 2px solid {GOLD}; }}
.up-legend span {{ margin-right: 6px; }}
.up-table {{ width: 100%; border-collapse: collapse; font-size: .93rem; }}
.up-table th {{ font-family: {SERIF}; color: {GOLD}; text-align: left; border-bottom: 2px solid {GOLD_DEEP}; padding: 5px 6px; }}
.up-table td {{ color: {TEXT}; border-bottom: 1px solid rgba(169,122,44,.40); padding: 5px 6px; vertical-align: top; }}
.up-table td.up-diff {{ color: {GOLD}; font-weight: 700; }}
.up-pop {{ display: inline-block; position: relative; vertical-align: top; }}
.up-pop > summary {{ list-style: none; cursor: pointer; display: inline; }}
.up-pop > summary::-webkit-details-marker {{ display: none; }}
.up-pop > summary .up-chip {{ text-decoration: underline dotted rgba(15,18,48,.6); text-underline-offset: 2px; }}
.up-pop[open] > summary .up-chip {{ outline: 2px solid {GOLD}; }}
.up-popbody {{ position: absolute; z-index: 1000; left: 0; top: calc(100% + 4px); width: 340px; max-width: 80vw;
              background: {CARD}; color: {TEXT}; border: 1px solid {GOLD}; border-radius: 6px; padding: .7rem .85rem;
              box-shadow: 0 8px 24px rgba(0,0,0,.65); font-size: .86rem; line-height: 1.45; text-align: left;
              white-space: normal; font-weight: 400; }}
.up-pop-r .up-popbody {{ left: auto; right: 0; }}
.up-pop-title {{ font-family: {SERIF}; color: {GOLD}; font-weight: 700; font-size: 1rem; margin-bottom: .3rem; }}
.up-pop-title .up-n {{ font-size: .95rem; }}
.up-pop-text {{ color: {TEXT}; }}
.up-pop-src {{ color: {MUTED}; font-size: .78rem; margin-top: .45rem; font-style: italic; }}
.up-school {{ display: inline-flex; align-items: center; gap: .4rem; background: {CARD}; color: {TEXT};
             border: 1px solid {GOLD}; border-radius: 999px; padding: .12rem .7rem .12rem .45rem;
             font-family: {SERIF}; font-size: .9rem; font-weight: 700; vertical-align: middle; }}
.up-school::before {{ content: ""; width: 15px; height: 15px; background: url("{WHEEL}") no-repeat center;
                     background-size: 15px 15px; }}
.up-school .up-n {{ font-weight: 400; font-size: .95rem; }}
.up-hscroll {{ overflow-x: auto; -webkit-overflow-scrolling: touch; max-width: 100%; }}
.up-hscroll > table {{ min-width: 100%; }}
.up-evs {{ margin: .3rem 0; }}
.up-ev {{ border-top: 1px solid rgba(233,196,106,.30); padding: .4rem 0 .3rem 0; }}
.up-ev-h {{ font-weight: 700; color: {GOLD}; }}
.up-ev dl {{ display: grid; grid-template-columns: minmax(7.5rem, auto) 1fr; gap: .1rem .7rem; margin: .2rem 0 0 0; }}
.up-ev dt {{ color: {MUTED}; font-size: .88rem; }}
.up-ev dd {{ margin: 0; color: {TEXT}; }}
.up-moon {{ display: inline-block; vertical-align: middle; line-height: 0; }}
.up-today-moon {{ display: flex; gap: 1rem; align-items: center; flex-wrap: wrap; }}
.up-cnt {{ font-family: {SERIF}; font-size: 2.1rem; font-weight: 700; color: {GOLD}; line-height: 1; }}
a {{ color: {LINK}; }}
@media (pointer: coarse) {{
  .up-grid td {{ height: auto; min-height: 80px; }}
  div[data-testid="stRadio"] label {{ padding: 6px 4px; }}
  button {{ min-height: 44px; }}
}}
@media (max-width: 640px) {{
  .up-popbody {{ position: static; width: auto; max-width: none; margin-top: 4px; }}
  .up-title {{ font-size: 1.5rem; }} .up-brahmi {{ font-size: 1.25rem; }}
  .up-big {{ font-size: 1.28rem; }}
  .up-head svg {{ width: 48px; height: 58px; }}
  .up-grid td {{ padding: 3px 3px; }}
}}
</style>
"""

_PIN = orn.data_uri(orn.dharmachakra_svg(32, color=GOLD, hub="#ffffff"))
LOCATOR_CSS = f"""
.up-loc, .tq-loc, .sl-loc {{ display:flex; flex-wrap:wrap; align-items:center; gap:.5rem .8rem; margin:.1rem 0 .5rem 0;
          font-family: {SERIF}; }}
.up-loc-btn, .tq-loc-btn, .sl-loc-btn {{ background:{LAPIS}; color:#ffffff; border:1px solid {GOLD}; border-radius:6px;
              padding:.35rem .8rem .35rem 2rem; font-weight:700; font-size:.92rem; cursor:pointer; min-height:36px;
              background-image:url("{_PIN}"); background-repeat:no-repeat; background-position:.55rem center;
              background-size:16px 16px; }}
.up-loc-btn:hover, .tq-loc-btn:hover, .sl-loc-btn:hover {{ background-color:{HOVER}; }}
.up-loc-btn:focus-visible, .tq-loc-btn:focus-visible, .sl-loc-btn:focus-visible {{ outline:2px solid {GOLD}; outline-offset:2px; }}
.up-loc-place, .tq-loc-place, .sl-loc-place {{ color:{TEXT}; font-size:.95rem; }}
.up-loc-status, .tq-loc-status, .sl-loc-status {{ color:{MUTED}; font-size:.88rem; }}
.up-loc-status a, .tq-loc-status a, .sl-loc-status a {{ color:{LINK}; }}
@media (pointer: coarse) {{ .up-loc-btn, .tq-loc-btn, .sl-loc-btn {{ min-height:44px; }} }}
"""

# Streamlit's own widgets, text and menus, pinned to the app's colours so it reads the same in light or dark
# mode, and even if .streamlit/config.toml is missing. Every pair is at least 7:1.
FORCE_CSS = f"""
<style>
:root {{ color-scheme: dark; }}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stBottom"] > div {{ color: {TEXT}; }}
.stApp {{ background-color: {BG}; }}
[data-testid="stHeader"] {{ background: rgba(15,18,48,.92); color: {TEXT}; }}
[data-testid="stHeader"] button, [data-testid="stHeader"] a, [data-testid="stToolbar"] *,
[data-testid="stSidebarCollapseButton"] *, [data-testid="stExpandSidebarButton"] *, [data-testid="stSidebarCollapsedControl"] * {{
  color: {TEXT} !important; fill: currentColor; }}
[data-testid="stSidebar"], [data-testid="stSidebar"] > div {{ background-color: {SIDEBAR} !important; color: {TEXT}; }}
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li,
[data-testid="stText"], [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p, label, legend,
[data-testid="stRadio"] label, [data-testid="stRadio"] p, [data-testid="stCheckbox"] p, [data-testid="stToggle"] p,
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] p {{ color: {TEXT} !important; }}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p, .stCaption, small,
[data-testid="stWidgetLabel"] [data-testid="stTooltipIcon"] {{ color: {MUTED} !important; }}
[data-testid="stMarkdownContainer"] a, [data-testid="stCaptionContainer"] a {{ color: {LINK} !important; }}
[data-testid="stMarkdownContainer"] code {{ background: {CARD}; color: {GOLD}; }}
h1, h2, h3, h4, h5, h6, [data-testid="stHeading"] * {{ color: {GOLD} !important; }}
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"], [data-baseweb="select"] > div,
[data-testid="stNumberInputContainer"], [data-testid="stDateInput"] [data-baseweb="input"] {{
  background-color: {CARD} !important; border-color: rgba(233,196,106,.55) !important; color: {TEXT} !important; }}
[data-baseweb="input"] input, [data-baseweb="base-input"] input, textarea, [data-baseweb="select"] input,
[data-baseweb="select"] div, [data-baseweb="select"] span {{ color: {TEXT} !important; -webkit-text-fill-color: {TEXT}; background-color: transparent; }}
input::placeholder, textarea::placeholder {{ color: {MUTED} !important; -webkit-text-fill-color: {MUTED}; opacity: 1; }}
[data-baseweb="select"] svg, [data-testid="stNumberInputContainer"] svg {{ color: {TEXT} !important; fill: currentColor; }}
[data-testid="stNumberInputStepDown"], [data-testid="stNumberInputStepUp"] {{ background: {CARD} !important; color: {TEXT} !important; }}
[data-baseweb="popover"] > div, [data-baseweb="popover"] ul, [data-baseweb="menu"], [role="listbox"] {{
  background-color: {CARD} !important; color: {TEXT} !important; border-color: {GOLD_DEEP} !important; }}
[data-baseweb="popover"] li, [role="option"] {{ color: {TEXT} !important; background-color: {CARD}; }}
[data-baseweb="popover"] li:hover, [role="option"]:hover, [role="option"][aria-selected="true"] {{ background-color: {HOVER} !important; }}
[data-baseweb="tag"] {{ background-color: {LAPIS} !important; color: #ffffff !important; }}
[data-baseweb="tag"] * {{ color: #ffffff !important; }}
[data-baseweb="calendar"], [data-baseweb="calendar"] * {{ background-color: {CARD}; color: {TEXT}; }}
[data-baseweb="tooltip"], [data-baseweb="tooltip"] * {{ background-color: {CARD} !important; color: {TEXT} !important; }}
[data-testid^="stBaseButton-secondary"], [data-testid="stDownloadButton"] button, .stButton > button {{
  background-color: {CARD} !important; color: {TEXT} !important; border: 1px solid {GOLD} !important; }}
[data-testid^="stBaseButton-secondary"]:hover, [data-testid="stDownloadButton"] button:hover, .stButton > button:hover {{
  background-color: {HOVER} !important; color: #ffffff !important; }}
[data-testid^="stBaseButton-primary"] {{ background-color: {LAPIS} !important; color: #ffffff !important; border: 1px solid {GOLD} !important; }}
[data-testid^="stBaseButton"] p {{ color: inherit !important; }}
[data-testid="stRadio"] [role="radio"] > div:first-child, [data-baseweb="radio"] > div:first-child {{ border-color: {GOLD} !important; }}
[data-baseweb="checkbox"] [role="checkbox"], [data-baseweb="checkbox"] > div:first-child {{ border-color: {GOLD} !important; }}
[data-testid="stExpander"] details, [data-testid="stExpander"] > details {{ background-color: {CARD} !important;
  border-color: rgba(233,196,106,.45) !important; color: {TEXT} !important; }}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * {{ color: {GOLD} !important; background-color: transparent; }}
[data-testid="stExpander"] summary:hover {{ background-color: #222858 !important; }}
[data-baseweb="tab"], [data-baseweb="tab"] p {{ color: {TEXT} !important; }}
[data-baseweb="tab"][aria-selected="true"], [data-baseweb="tab"][aria-selected="true"] p {{ color: {GOLD} !important; }}
[data-testid="stAlertContainer"], [data-testid="stAlert"] > div {{ background-color: {CARD} !important; color: {TEXT} !important;
  border: 1px solid {GOLD_DEEP}; }}
[data-testid="stAlertContainer"] *, [data-testid="stAlert"] * {{ color: {TEXT} !important; }}
[data-testid="stTable"] table, [data-testid="stTable"] th, [data-testid="stTable"] td {{ color: {TEXT} !important;
  background-color: {CARD} !important; border-color: rgba(233,196,106,.3) !important; }}
[data-testid="stTable"] th {{ color: {GOLD} !important; }}
[data-testid="stSpinner"], [data-testid="stSpinner"] * {{ color: {TEXT} !important; }}
[data-testid="stToast"] {{ background-color: {CARD} !important; color: {TEXT} !important; }}
[data-testid="stDialog"] div:has(> [role="dialog"]), [role="dialog"] {{ background-color: {CARD} !important; color: {TEXT} !important; }}
hr {{ border-color: rgba(233,196,106,.35) !important; }}
</style>
"""

SUBTITLE = "the Buddhist calendars of Theravada, Mahayana and Vajrayana, from NASA JPL astronomy"
TITLE_BRAHMI = "𑀉𑀧𑁄𑀲𑀣"


def apply():
    st.html(CSS)
    st.html(FORCE_CSS)
    st.html("<style>" + LOCATOR_CSS + "</style>")


def n(text: str, lang: str, big: bool = False) -> str:
    """Text in a tradition's own script, in the right font."""
    if not text:
        return ""
    return f"<span class='up-n{' up-n-big' if big else ''}' lang='{html.escape(lang)}'>{html.escape(text)}</span>"


def bi(en: str, native: str = "", lang: str = "") -> str:
    """'English · native' with the native part in its script's font."""
    out = html.escape(en)
    if native:
        out += " · " + n(native, lang)
    return out


def school_badge(school: str) -> str:
    en, nat, lang = SCHOOL_LABEL.get(school, SCHOOL_LABEL["theravada"])
    return (f"<span class='up-school' title='Default calendar and holy days follow {en} practice'>{en} "
            f"{n(nat, lang)}</span>")


def header(subtitle: str = "", school: str | None = None):
    gate = orn.torana_svg(56, 68)
    sub = html.escape(subtitle or SUBTITLE)
    badge = f" {school_badge(school)}" if school else ""
    st.html(f"<div class='up-head'>{gate}<div><div class='up-title'>Sky Uposatha "
            f"<span class='up-brahmi' lang='pi-Brah' title='Uposatha in Brahmi, the script of the Ashokan edicts'>"
            f"{TITLE_BRAHMI}</span></div><div class='up-sub'>{sub}{badge}</div></div></div>"
            f"<div class='up-frieze' role='presentation'></div>")


def chip(kind: str, text: str, native: str = "", lang: str = "") -> str:
    inner = html.escape(text)
    if native:
        inner += " " + n(native, lang)
    return f"<span class='up-chip' style='background:{CHIP.get(kind, '#ecdfc8')}'>{inner}</span>"


def legend(kinds=None) -> str:
    ks = [k for k in KIND_LABEL if kinds is None or k in kinds]
    return "<div class='up-legend'>" + "".join(chip(k, KIND_LABEL[k]) for k in ks) + "</div>"


def moon(illum: float, waxing: bool, size: int = 22) -> str:
    return f"<span class='up-moon'>{orn.moon_phase_svg(illum, waxing, size)}</span>"
