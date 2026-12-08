# Third-party material

Sky Uposatha's own code is under the MIT License (see LICENSE). The material below keeps its own licence.

- **NASA JPL DE440s** planetary ephemeris (ephem/de440s.bsp), from ssd.jpl.nasa.gov; a work of the US government. The precomputed table `data/sky_events.csv.gz` is derived from it.
- **Myanmar calendar algorithm**: `myanmar_calendar.py` is a Python port of the core of ceMmDateTime.js from https://github.com/yan9a/mmcal, MIT License, Copyright (c) 2018 Yan Naing Aye. The licence text:

  > Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

- **holidays** library (https://github.com/vacanza/holidays), MIT License, (c) Vacanza team and contributors:
  - the Thai year-type tables in `thai_calendar.py` (ATHIKAWAN_YEARS, ATHIKAMAT_YEARS, START_DATE) come from `holidays/calendars/thai.py` (based there on Ninenik Narkdee's PHP implementation and the myhora.com Thai calendars);
  - `data/srilanka_poya_2003_2027.json` lists the Sri Lankan full-moon poya days of 2003-2027 from the library's Sri Lanka holidays (Government of Sri Lanka gazettes);
  - the library is also used, only in `tools/validate.py`, to check the Thai, Myanmar and Mongolian dates.
- **Janson's tables**: `tools/ref/janson_*.json` transcribe Tables 1 and 9 of S. Janson, *Tibetan calendar mathematics* (2007, arXiv:1401.6285), used as reference data in the tests.
- **Noto Sans Brahmi** (a subset of five letters in `assets/fonts/UpBrahmi-Regular.woff2` and `launcher/icons/`): © 2022 The Noto Project Authors, SIL Open Font License 1.1 (licence files alongside).
- **Validation only** (not shipped with the app): lunardate (Hong Kong Observatory tables) and korean-lunar-calendar (KASI data).
