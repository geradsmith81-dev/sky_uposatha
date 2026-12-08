## How Sky Uposatha works

Buddhists keep their holy days by several calendars. Most are lunar or lunisolar: months follow the Moon, and an extra month is added every two or three years to keep them in step with the seasons. Sky Uposatha computes six of them. Three use the Sun and Moon from NASA JPL's DE440s ephemeris (via Skyfield); three are arithmetic, worked out the way their almanac-makers do.

### The six calendars

**Sinhala poya (Theravada, Sri Lanka).** Each lunar month has four *uposatha* days: the full-moon *poya*, the new-moon day (*amavaka*) and the two eighth days (*atawaka*). The almanac fixes them by the lunar day (*tithi*, a twelfth of the Moon's 12° steps away from the Sun). The app takes the day whose 5 pm (local time) is nearest the middle of the lunar day; for Sri Lanka this gives the government's poya day 301 times in the 309 poya days of 2003–2027, the rest one day off. For those years the app uses the official dates. Months are named by the sidereal sign the Sun enters during them (the *true Citra* ayanamsa: the star Spica held at 180°): Mesa gives Bak, Vasabha gives Vesak, and so on. A lunation in which the Sun enters no sign is an extra (*adhi*) month. The other rule in the settings, *Day of the Moon's phase*, simply takes the date of each full, new and quarter moon at your place.

**Thai lunar (Thailand, Laos, Cambodia).** Arithmetic, from the Thai year types: an ordinary year of 354 days, an *athikawan* year with a 30-day seventh month, and an *athikamat* year with a second eighth month. Months alternate 29 and 30 days; *Wan Phra* falls on the 8th and 15th of the waxing moon and the 8th and last day of the waning moon. In an *athikamat* year Thailand and Laos move Makha and Visakha Bucha one month later; Cambodia does not. The year types (1914–2157) come from the *holidays* library.

**Myanmar.** Arithmetic, after Yan Naing Aye's reconstruction of the Myanmar calendar: the mean solar year and lunar month of the Burmese astronomical texts, *watat* (intercalary) years with a second Waso, and the era-by-era rules and exceptions used since the kings. Thingyan, the water festival, runs from *akya* to *atat*, the times the Sun is reckoned to pass into the new year.

**East Asian lunar (China, Korea, Vietnam).** Computed from JPL by the modern rule (Chinese national standard GB/T 33661-2017): a month begins on the day, at the country's meridian, that holds the new moon; the month holding the winter solstice is the 11th; when 13 months begin between two winter solstices, the first month without a major solar term is the leap month. China counts at 120° E (UTC+8), Korea at 135° E (UTC+9), Vietnam at 105° E (UTC+7, since 1968), so a new moon near midnight can begin a month a day apart: in 1985 Vietnam's New Year came a month before China's.

**Japanese.** Since 1873 Japanese temples have kept most festivals on the Gregorian date: Nehan-e on 15 February, Hanamatsuri on 8 April, Jodo-e on 8 December. The two *Higan* weeks are the seven days centred on the equinox days, which the app takes from JPL in Japan Standard Time. *Obon* is in July, August or (in Okinawa) the old lunar month, as chosen in the settings.

**Tibetan (Phugpa and Tsurphu).** Arithmetic, from the Kalacakra Tantra, as set out by Svante Janson (*Tibetan calendar mathematics*, 2007). Each lunar day ends at a computed instant (the mean motion of the Moon, corrected by tables for the Moon's and Sun's anomalies); a civil day takes the number of the lunar day that ends in it. So a number can be skipped, or repeated (the first of the pair is the "extra" day). Phugpa, the calendar of the Dalai Lama's Men-Tsee-Khang, inserts leap months when the intercalation index is 48 or 49; Tsurphu, the Karma Kagyu calendar, when it is 0 or 1, as the Kalacakra Tantra has it. A holy day whose number is skipped is kept on the day before; one that is repeated, on the second day.

### The Moon and the Sun

New moons, quarters, full moons, the 24 solar terms, the Sun's entry into each sidereal sign and the midpoints of the 15th and 30th lunar days are taken from DE440s for 1850–2150 and stored in `data/sky_events.csv.gz` (rebuild with `python tools/build_tables.py`). The Today page computes the Moon's phase and the Sun's sidereal place live.

### What the app does not do

It does not announce dates: temples, sanghas and national almanacs do. Where a community decides by its own almanac or by sighting, the app gives a model, and the Traditions page says so. The Bhutanese and Mongolian versions of the Kalacakra calendar, the Dhammayut *pakkhaganana* and the Newar calendar are not computed; the nearest model is named.

### Range and checks

Dates run from 1850 to 2149 for the calendars that use JPL, 1914–2157 for the Thai and 1850–2150 for the others. Every calendar is checked against independent published data; the results are in `docs/VALIDATION.md` and are re-run with `python tools/validate.py`.
