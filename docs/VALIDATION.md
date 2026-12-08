# Validation

Run `python tools/validate.py` (after `pip install -r requirements-validation.txt`) to repeat every check below. Results of 4 December 2026.

| Check | Agree | Of | Note |
|---|---:|---:|---|
| Tibetan: Phugpa Losar 1927-2046 (Janson Table 1) | 120 | 120 |  |
| Tibetan: phugpa Losar 2000-2030 (Janson Table 9) | 31 | 31 |  |
| Tibetan: tsurphu Losar 2000-2030 (Janson Table 9) | 31 | 31 |  |
| Tibetan: phugpa leap months 2000-2020 (Janson Table 7) | 8 | 8 |  |
| Tibetan: tsurphu leap months 2000-2020 (Janson Table 7) | 8 | 8 |  |
| Tibetan: phugpa repeated/skipped days 2012 (Janson Table 8), months | 12 | 12 |  |
| Tibetan: tsurphu repeated/skipped days 2012 (Janson Table 8), months | 12 | 12 |  |
| East Asian: China vs Hong Kong Observatory, days 1900-2099 | 72928 | 73018 | differing years: 1906, 2057, 2097 |
| East Asian: Korea vs KASI, days 1900-2050 | 54940 | 55090 | differing years: 1904, 1905, 1908, 1911, 1912 |
| Sinhala: computed poya dates vs official 2003-2027 | 301 | 309 | (JPL model, no table) |
| Sinhala: computed month names vs official 2003-2027 | 306 | 309 | (adhi naming 2004, 2023) |
| Sinhala: with the official table | 309 | 309 |  |
| Thai/Khmer: holy days 1914-2156 vs holidays library | 3402 | 3402 |  |
| Thai: wan phra days, whole years 1915-2155 | 241 | 241 |  |
| Thai: Visakha Bucha 2023-2026 (announced dates) | 4 | 4 |  |
| Myanmar: full-moon festivals 1940-2099 vs holidays library | 800 | 800 |  |
| Myanmar: Thingyan 1940-2099 vs holidays library | 160 | 160 |  |
| Mongolia: Tsagaan Sar 2004-2030 vs Tsurphu Losar | 27 | 27 |  |

## Notes on the differences

* **China 1906, 2057, 2097.** In 2057 and 2097 the new moon falls one or two minutes after midnight in Beijing time by DE440s (2057-09-29 00:00:44, 2097-08-08 00:01:49 UTC+8); the Hong Kong Observatory tables put it just before midnight. In 1906 the Qing court's calendar used older rules; the app uses Beijing local mean time before 1929.
* **Korea 1904-1912.** Korea's reference meridian changed several times in those years (local mean time, UTC+8:30, UTC+9); KASI's tables and the app's assumed dates of change differ. From 1913 to 2050 every day agrees.
* **Sinhala poya dates.** The JPL model (the lunar day whose middle is nearest 5 pm in Sri Lanka) differs by one day on 8 of 309 official poya days of 2003-2027; for those years the official table is used. Outside them the model is a prediction.
* **Sinhala month names.** The sidereal-sign rule names the extra month of 2004 and 2023 *Adhi Nikini* where Sri Lanka named it *Adhi Esala* (and in 2023 placed it before Esala); the official names are used for 2003-2027.
* **Thai and Myanmar.** These checks compare the app with the `holidays` library, which is itself checked against the published Thai and Myanmar calendars; the Thai Visakha Bucha of 2023-2026 agrees with the dates announced.
* **Mongolia** keeps its own version of the Kalacakra calendar; its New Year agrees with the Tsurphu Losar in every year 2004-2030, so the app models it with Tsurphu. Single days can still differ.

## Tests

`python -m pytest tests` runs the engine and content tests (no extra packages needed), and `tools/` holds the reference tables transcribed from Janson (2007) in `tools/ref/`.
