"""
The schools and communities of Buddhism, and the calendar by which each keeps its holy days.

Each entry gives the calendars a community uses, with a preset of the app's settings that models its
practice. Practice varies inside every group and changes over time; the presets are models, and the notes
say whose practice they follow. The notes were written for this app from general knowledge (December 2026)
and were not checked page by page against the works named; see SOURCES.md.

Calendar keys (calendars.py): theravada, thai, myanmar, eastasian, japanese, tibetan.
Preset keys: school ("theravada"|"mahayana"|"vajrayana"), calendar, and optionally:
  thai_variant ("thai"|"lao"|"khmer"), ea_variant ("china"|"korea"|"vietnam"|"japan"),
  tib_version ("phugpa"|"tsurphu"), tib_school ("all"|"gelug"|"other"), rule ("almanac"|"phase"),
  upo_place ("colombo"|"local"), veg (festivals.VEG_DAYS key), jp_sect (festivals.JP_SECTS key),
  obon ("august"|"july"|"lunar"), navayana (bool).
"""
from __future__ import annotations

GROUPS = [("Theravada", "Theravāda"), ("Mahayana", "Mahāyāna"), ("Vajrayana", "Vajrayāna"),
          ("Modern movements", "")]

GB = "R. E. Buswell and D. S. Lopez, The Princeton Dictionary of Buddhism (2014)"
H = "P. Harvey, An Introduction to Buddhism (2nd ed., 2013)"

SECTS = [
    # ------------------------------------------------------------------------------------------ Theravada
    {"key": "sri_lanka", "name": "Sri Lankan Theravada (Siam, Amarapura and Ramanna Nikayas)", "native": ("ශ්‍රී ලංකා ථේරවාදය", "si"),
     "group": "Theravada", "where": "Sri Lanka and the Sri Lankan diaspora",
     "how": "The three fraternities (nikaya) of Sri Lankan monks keep the poya days of the Sinhala almanac, "
            "which the government publishes as public holidays: one full-moon poya each lunar month, named for "
            "the month (Duruthu, Navam ... Unduvap), with an extra 'adhi' month about every third year. The "
            "almanac fixes each poya from the lunar day (tithi); this app models it from NASA JPL and uses the "
            "official dates for 2003-2027.",
     "uses": [("theravada", "Sri Lanka: the government's poya days (official table 2003-2027, JPL model otherwise)",
               {"school": "theravada", "calendar": "theravada", "rule": "almanac", "upo_place": "colombo"})],
     "src": GB + "; Government of Sri Lanka public holiday gazettes 2003-2027 (via the holidays library)"},
    {"key": "maha_nikaya", "name": "Thai Maha Nikaya", "native": ("มหานิกาย", "th"), "group": "Theravada",
     "where": "Thailand (most Thai monasteries)",
     "how": "Keeps the holy days by the Thai lunar calendar printed in the national almanac: Wan Phra on the "
            "8th and 15th of the waxing and waning moon, Makha, Visakha and Asanha Bucha, and the rains "
            "retreat. In a year with a second eighth month, Makha and Visakha Bucha move one month later.",
     "uses": [("thai", "Thai lunar calendar", {"school": "theravada", "calendar": "thai", "thai_variant": "thai"})],
     "src": GB + "; " + H},
    {"key": "dhammayut", "name": "Thai Dhammayuttika Nikaya", "native": ("ธรรมยุติกนิกาย", "th"), "group": "Theravada",
     "where": "Thailand, Cambodia, and the Thai forest monasteries abroad",
     "how": "Founded by Prince Mongkut (later King Rama IV) in 1833. Its monasteries fix the uposatha by their "
            "own reckoning (pakkhaganana), which follows the Moon more closely and can differ by a day from "
            "the civil Thai calendar. That reckoning is not computed here: the Thai lunar calendar and the "
            "days of the Moon's phases (from JPL, at your place) are shown as the two nearest models.",
     "uses": [("thai", "Thai lunar calendar (the national holy days)", {"school": "theravada", "calendar": "thai", "thai_variant": "thai"}),
              ("theravada", "The Moon's phases at your place (nearest model of pakkhaganana)",
               {"school": "theravada", "calendar": "theravada", "rule": "phase", "upo_place": "local"})],
     "src": GB + "; " + H},
    {"key": "lao", "name": "Lao Buddhist Sangha", "native": ("ຄະນະສົງລາວ", "lo"), "group": "Theravada",
     "where": "Laos and the Lao diaspora",
     "how": "Keeps the same lunar months as Thailand, with the Lao festivals of the dead (Boun Khao Padap Din "
            "and Boun Khao Salak) and the That Luang festival.",
     "uses": [("thai", "Lao lunar calendar", {"school": "theravada", "calendar": "thai", "thai_variant": "lao"})],
     "src": GB},
    {"key": "khmer", "name": "Cambodian Mohanikay and Thammayut", "native": ("មហានិកាយ · ធម្មយុត្តិកនិកាយ", "km"), "group": "Theravada",
     "where": "Cambodia and the Khmer diaspora",
     "how": "The Khmer lunar calendar has the same months as the Thai, but keeps Meak Bochea and Visak Bochea "
            "in the third and sixth months even in a year with a second eighth month. Pchum Ben, the fifteen "
            "days for the dead, ends at the new moon of the tenth month.",
     "uses": [("thai", "Khmer lunar calendar", {"school": "theravada", "calendar": "thai", "thai_variant": "khmer"})],
     "src": GB + "; Cambodian public holiday lists (via the holidays library)"},
    {"key": "myanmar", "name": "Myanmar Sangha (Thudhamma, Shwegyin and others)", "native": ("မြန်မာ သံဃာ", "my"),
     "group": "Theravada", "where": "Myanmar and the Burmese diaspora",
     "how": "Keeps the Myanmar calendar: uposatha on the 8th and 15th of the waxing moon and the 8th and last "
            "day of the waning moon, the rains retreat from the full moon of Waso to the full moon of "
            "Thadingyut, and Thingyan at the new year.",
     "uses": [("myanmar", "Myanmar calendar", {"school": "theravada", "calendar": "myanmar"})],
     "src": GB + "; Yan Naing Aye, 'Myanmar calendar' algorithm and data (2013-2026)"},
    {"key": "forest_west", "name": "Forest Sangha monasteries in the West", "native": ("", ""), "group": "Theravada",
     "where": "Britain (Amaravati, Chithurst), North America, Australia, New Zealand, Europe",
     "how": "Monasteries of the Thai forest tradition of Ajahn Chah publish their own moon-day (uposatha) lists, "
            "set by the phases of the Moon in their own time zone. Modelled here by the days of the Moon's "
            "phases at your place.",
     "uses": [("theravada", "Moon days at your place", {"school": "theravada", "calendar": "theravada", "rule": "phase", "upo_place": "local"})],
     "src": H},
    # ------------------------------------------------------------------------------------------ Mahayana
    {"key": "chinese", "name": "Chinese Buddhism (Chan and Pure Land)", "native": ("汉传佛教", "zh"), "group": "Mahayana",
     "where": "China, Taiwan, Hong Kong, Singapore, Malaysia, and the Chinese diaspora",
     "how": "Temples keep the days of buddhas and bodhisattvas on the Chinese lunar calendar: Maitreya on New "
            "Year's Day, the three festivals of Guanyin, the Buddha's birthday on the 8th of the 4th month, "
            "Ullambana on the 15th of the 7th, Amitabha on the 17th of the 11th and the awakening on the 8th of "
            "the 12th (laba). Lay people often keep vegetarian days. Taiwan observes the Buddha's birthday "
            "officially on the second Sunday of May; Singapore and Malaysia keep Vesak on the Theravada date.",
     "uses": [("eastasian", "Chinese lunar calendar, with the 1st and 15th as vegetarian days",
               {"school": "mahayana", "calendar": "eastasian", "ea_variant": "china", "veg": "two"})],
     "src": GB + "; Chinese national standard GB/T 33661-2017 (calculation of the Chinese calendar)"},
    {"key": "korean", "name": "Korean Buddhism (Jogye, Taego, Cheontae)", "native": ("한국 불교", "ko"), "group": "Mahayana",
     "where": "South Korea and the Korean diaspora",
     "how": "The four great days (renunciation, parinirvana, the Buddha's birthday and the awakening) and "
            "Baekjung are kept on the Korean lunar calendar, computed for Korea's meridian; the Buddha's "
            "birthday is a public holiday. Temples hold monthly Jijang and Gwaneum services on the 18th and "
            "24th, and the summer and winter retreats begin on the 15th of the 4th and 10th months.",
     "uses": [("eastasian", "Korean lunar calendar", {"school": "mahayana", "calendar": "eastasian", "ea_variant": "korea"})],
     "src": GB + "; Korea Astronomy and Space Science Institute lunar calendar data (via korean-lunar-calendar)"},
    {"key": "vietnamese", "name": "Vietnamese Buddhism (Vietnam Buddhist Sangha)", "native": ("Phật giáo Việt Nam", "vi"),
     "group": "Mahayana", "where": "Vietnam and the Vietnamese diaspora",
     "how": "The Vietnamese lunar calendar is computed for Vietnam's meridian (UTC+7 since 1968), so it can "
            "differ by a day, or a month, from the Chinese. Phat Dan, the Buddha's birthday, is kept on the 15th "
            "of the 4th month, and Vu Lan on the 15th of the 7th; many lay people keep vegetarian days.",
     "uses": [("eastasian", "Vietnamese lunar calendar, 1st and 15th vegetarian days",
               {"school": "mahayana", "calendar": "eastasian", "ea_variant": "vietnam", "veg": "two"})],
     "src": GB},
    {"key": "jodo", "name": "Jodo-shu", "native": ("浄土宗", "ja"), "group": "Mahayana", "where": "Japan",
     "how": "The Pure Land school of Honen. Like all Japanese schools it keeps its festivals on the Gregorian "
            "date; its head temple Chion-in holds Gyoki, Honen's memorial, on 18-25 April.",
     "uses": [("japanese", "Japanese temple year", {"school": "mahayana", "calendar": "japanese", "jp_sect": "jodo"})],
     "src": GB},
    {"key": "shin_nishi", "name": "Jodo Shinshu Hongwanji-ha (Nishi Hongwanji)", "native": ("浄土真宗本願寺派", "ja"),
     "group": "Mahayana", "where": "Japan; the Buddhist Churches of America and Hawaii",
     "how": "Shinran's school. Ho'onko, its most important service, is held at Nishi Hongwanji on 9-16 January, "
            "the Gregorian equivalent of Shinran's death.",
     "uses": [("japanese", "Japanese temple year", {"school": "mahayana", "calendar": "japanese", "jp_sect": "shin_nishi"})],
     "src": GB},
    {"key": "shin_higashi", "name": "Shinshu Otani-ha (Higashi Honganji)", "native": ("真宗大谷派", "ja"),
     "group": "Mahayana", "where": "Japan",
     "how": "Keeps Ho'onko on 21-28 November, Shinran's death on the old lunar date as written.",
     "uses": [("japanese", "Japanese temple year", {"school": "mahayana", "calendar": "japanese", "jp_sect": "shin_higashi"})],
     "src": GB},
    {"key": "soto", "name": "Soto Zen", "native": ("曹洞宗", "ja"), "group": "Mahayana", "where": "Japan, and Zen centres worldwide",
     "how": "Keeps Jodo-e (Rohatsu) on 8 December after a week of intensive zazen, Nehan-e and Hanamatsuri, and "
            "the memorials of Dogen and Bodhidharma.",
     "uses": [("japanese", "Japanese temple year", {"school": "mahayana", "calendar": "japanese", "jp_sect": "soto"})],
     "src": GB},
    {"key": "rinzai", "name": "Rinzai Zen", "native": ("臨済宗", "ja"), "group": "Mahayana", "where": "Japan, and Zen centres worldwide",
     "how": "Keeps the same Buddha days as Soto, with the memorials of Linji and Bodhidharma.",
     "uses": [("japanese", "Japanese temple year", {"school": "mahayana", "calendar": "japanese", "jp_sect": "rinzai"})],
     "src": GB},
    {"key": "nichiren", "name": "Nichiren-shu", "native": ("日蓮宗", "ja"), "group": "Mahayana", "where": "Japan",
     "how": "Keeps Oeshiki, Nichiren's memorial, on 13 October and his birthday on 16 February. (Soka Gakkai and "
            "Nichiren Shoshu, other movements in Nichiren's lineage, have their own observances.)",
     "uses": [("japanese", "Japanese temple year", {"school": "mahayana", "calendar": "japanese", "jp_sect": "nichiren"})],
     "src": GB},
    {"key": "shingon", "name": "Shingon", "native": ("真言宗", "ja"), "group": "Mahayana", "where": "Japan (Mount Koya, To-ji)",
     "how": "Kukai's esoteric school keeps Shomieku on 21 March and the 21st of each month in his memory, and his "
            "birthday on 15 June.",
     "uses": [("japanese", "Japanese temple year", {"school": "mahayana", "calendar": "japanese", "jp_sect": "shingon"})],
     "src": GB},
    {"key": "tendai", "name": "Tendai", "native": ("天台宗", "ja"), "group": "Mahayana", "where": "Japan (Mount Hiei)",
     "how": "Saicho's school keeps Sange-e, his memorial, on 4 June at Enryaku-ji.",
     "uses": [("japanese", "Japanese temple year", {"school": "mahayana", "calendar": "japanese", "jp_sect": "tendai"})],
     "src": GB},
    {"key": "okinawa", "name": "Okinawan practice", "native": ("沖縄", "ja"), "group": "Mahayana", "where": "Okinawa",
     "how": "Okinawa still keeps Obon (Ukui) and many family rites by the old lunar calendar.",
     "uses": [("japanese", "Japanese year with the lunar Obon", {"school": "mahayana", "calendar": "japanese", "obon": "lunar", "jp_sect": "none"})],
     "src": GB},
    # ------------------------------------------------------------------------------------------ Vajrayana
    {"key": "gelug", "name": "Gelug", "native": ("དགེ་ལུགས།", "bo"), "group": "Vajrayana",
     "where": "Tibet, India (Dharamsala), Mongolia, Ladakh, and centres worldwide",
     "how": "The school of the Dalai Lamas follows the Phugpa calendar published by the Men-Tsee-Khang in "
            "Dharamsala. Monlam Chenmo after Losar and Ganden Ngamcho, the memorial of Tsongkhapa, are its own "
            "great days.",
     "uses": [("tibetan", "Phugpa calendar", {"school": "vajrayana", "calendar": "tibetan", "tib_version": "phugpa", "tib_school": "gelug"})],
     "src": GB + "; S. Janson, Tibetan calendar mathematics (2007)"},
    {"key": "nyingma", "name": "Nyingma", "native": ("རྙིང་མ།", "bo"), "group": "Vajrayana", "where": "Tibet, Nepal, India, Bhutan, and worldwide",
     "how": "Follows the Phugpa calendar (the Mindrolling tradition helped shape it); Guru Rinpoche's day on the "
            "10th of each month and his birthday on the 10th of the sixth month are central.",
     "uses": [("tibetan", "Phugpa calendar", {"school": "vajrayana", "calendar": "tibetan", "tib_version": "phugpa", "tib_school": "other"})],
     "src": GB + "; S. Janson, Tibetan calendar mathematics (2007)"},
    {"key": "sakya", "name": "Sakya", "native": ("ས་སྐྱ།", "bo"), "group": "Vajrayana", "where": "Tibet, India, Nepal, and worldwide",
     "how": "Follows the Phugpa calendar.",
     "uses": [("tibetan", "Phugpa calendar", {"school": "vajrayana", "calendar": "tibetan", "tib_version": "phugpa", "tib_school": "other"})],
     "src": GB},
    {"key": "karma_kagyu", "name": "Karma Kagyu", "native": ("ཀརྨ་བཀའ་བརྒྱུད།", "bo"), "group": "Vajrayana",
     "where": "Tibet (Tsurphu), Sikkim (Rumtek), and centres worldwide",
     "how": "The Karmapas' school keeps the Tsurphu calendar, introduced in 1447 from the 3rd Karmapa's "
            "commentaries. It inserts leap months by the original Kalacakra rule, so its New Year is a month "
            "earlier than Phugpa's in some years (2022, 2030) and a day apart in others (2025), and single "
            "days often differ.",
     "uses": [("tibetan", "Tsurphu calendar", {"school": "vajrayana", "calendar": "tibetan", "tib_version": "tsurphu", "tib_school": "other"})],
     "src": "S. Janson, Tibetan calendar mathematics (2007), appendix A.2; " + GB},
    {"key": "other_kagyu", "name": "Drikung and Drukpa Kagyu", "native": ("འབྲི་གུང་བཀའ་བརྒྱུད། · འབྲུག་པ་བཀའ་བརྒྱུད།", "bo"),
     "group": "Vajrayana", "where": "Tibet, Ladakh, Bhutan (Drukpa, the state church), Nepal",
     "how": "Bhutan keeps its own version of the Kalacakra calendar, which has Phugpa's leap months in most "
            "years but differs from it in some (Janson 2007, appendix A.4); it is not computed here and is "
            "modelled by Phugpa. Bhutan keeps Guru Rinpoche's birthday on the 10th of its fifth month.",
     "uses": [("tibetan", "Phugpa calendar (nearest model)", {"school": "vajrayana", "calendar": "tibetan", "tib_version": "phugpa", "tib_school": "other"})],
     "src": "S. Janson, Tibetan calendar mathematics (2007), appendix A.4"},
    {"key": "mongolian", "name": "Mongolian Buddhism (Gandantegchinlen)", "native": ("Монголын Буддизм", "mn"),
     "group": "Vajrayana", "where": "Mongolia, Buryatia, Kalmykia, Tuva",
     "how": "The Mongolian version of the Kalacakra calendar has the Tsurphu leap months; its New Year (Tsagaan "
            "Sar) falls on the Tsurphu Losar in every year 2004-2030 (checked here against Mongolia's public "
            "holidays). Single days can still differ.",
     "uses": [("tibetan", "Tsurphu calendar (nearest model)", {"school": "vajrayana", "calendar": "tibetan", "tib_version": "tsurphu", "tib_school": "gelug"})],
     "src": "S. Janson, Tibetan calendar mathematics (2007), appendix A.3; Mongolian public holidays (via the holidays library)"},
    {"key": "newar", "name": "Newar Vajrayana", "native": ("", ""), "group": "Vajrayana", "where": "Kathmandu Valley, Nepal",
     "how": "The Newar Buddhists of Nepal keep their festivals on the Nepal Sambat lunar calendar, a South Asian "
            "lunisolar calendar that this app does not compute.",
     "uses": [], "src": GB},
    # ------------------------------------------------------------------------------------------ modern
    {"key": "navayana", "name": "Navayana (Ambedkarite Buddhism)", "native": ("नवयान", "hi"), "group": "Modern movements",
     "where": "India, especially Maharashtra",
     "how": "The movement of B. R. Ambedkar, who with several hundred thousand followers became Buddhist in Nagpur "
            "on 14 October 1956. It marks Buddha Purnima on the Vaisakha full moon, Dhammachakra Pravartan Din "
            "and Ambedkar Jayanti. Modelled with the Moon's phases at your place and those two dates.",
     "uses": [("theravada", "Moon days at your place, with Ambedkar's dates",
               {"school": "theravada", "calendar": "theravada", "rule": "phase", "upo_place": "local", "navayana": True})],
     "src": GB + "; " + H},
    {"key": "triratna", "name": "Western convert sanghas", "native": ("", ""), "group": "Modern movements",
     "where": "Europe, the Americas, Australia",
     "how": "Many Western Buddhist groups keep Buddha Day (Vesak) on the full moon of May, Sangha Day and Dharma "
            "Day on other full moons, and Bodhi Day on 8 December; the Japanese year and the Moon days at your "
            "place are the nearest models.",
     "uses": [("theravada", "Moon days at your place", {"school": "theravada", "calendar": "theravada", "rule": "phase", "upo_place": "local"}),
              ("japanese", "Japanese temple year (Bodhi Day 8 December)", {"school": "mahayana", "calendar": "japanese", "jp_sect": "none"})],
     "src": H},
]

CAL_ORDER = [("theravada", "Sinhala poya calendar"), ("thai", "Thai, Lao and Khmer lunar calendars"),
             ("myanmar", "Myanmar calendar"), ("eastasian", "East Asian lunar calendar"),
             ("japanese", "Japanese temple year"), ("tibetan", "Tibetan Kalacakra calendar")]


def by_calendar() -> dict:
    out = {}
    for s in SECTS:
        for cal, label, preset in s["uses"]:
            out.setdefault(cal, []).append((s, label, preset))
    return out
