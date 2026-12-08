"""
The holy days of each calendar, their names in the tradition's own script, and a short note on each.

FEASTS[key] = (English name, {lang: native name}, kind)
EXPLAIN[key] = (text, sources)

The notes are short summaries written for this app from general knowledge of the traditions; they say
what the day commemorates as the tradition itself tells it ("tradition holds..."), and were not checked
page by page against the sources named (SOURCES.md says so). Spellings in non-Latin scripts that were not
checked against a reference are listed in UNVERIFIED and marked with a dagger in the app.

Kinds (chip colours in theme.py): great, poya, uposatha, retreat, bodhisattva, teacher, newyear, ancestors,
solar, fast, monthly, folk.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta

import eastasian_calendar as ea
import japanese_calendar as jc
import myanmar_calendar as mc
import sky_engine
import thai_calendar as thc
import theravada_calendar as tv
import tibetan_calendar as tib


@dataclass
class Obs:
    date: date
    key: str
    name: str
    native: str = ""
    lang: str = ""
    kind: str = "great"
    note: str = ""
    days: int = 1              # length, for multi-day festivals (shown on the first day)

    @property
    def end(self) -> date:
        return self.date + timedelta(days=self.days - 1)


# ------------------------------------------------------------------------------------------------- names
FEASTS = {
    # --- Theravada: the twelve poya days of Sri Lanka, by month sign
    "poya_bak": ("Bak Poya", {"si": "බක් පොහොය"}, "poya"),
    "poya_vesak": ("Vesak Poya", {"si": "වෙසක් පොහොය", "pi": "Vesakha Puja"}, "great"),
    "poya_poson": ("Poson Poya", {"si": "පොසොන් පොහොය"}, "great"),
    "poya_esala": ("Esala Poya", {"si": "ඇසල පොහොය", "pi": "Asalha Puja"}, "great"),
    "poya_nikini": ("Nikini Poya", {"si": "නිකිණි පොහොය"}, "poya"),
    "poya_binara": ("Binara Poya", {"si": "බිනර පොහොය"}, "poya"),
    "poya_vap": ("Vap Poya", {"si": "වප් පොහොය"}, "retreat"),
    "poya_il": ("Il Poya", {"si": "ඉල් පොහොය"}, "poya"),
    "poya_unduvap": ("Unduvap Poya", {"si": "උඳුවප් පොහොය"}, "poya"),
    "poya_duruthu": ("Duruthu Poya", {"si": "දුරුතු පොහොය"}, "poya"),
    "poya_navam": ("Navam Poya", {"si": "නවම් පොහොය", "pi": "Magha Puja"}, "great"),
    "poya_medin": ("Medin Poya", {"si": "මැදින් පොහොය"}, "poya"),
    "poya_adhi": ("Adhi Poya (extra month)", {"si": "අධි පොහොය"}, "poya"),
    "vas_begins": ("Vas begins (rains retreat)", {"si": "වස් එළඹීම", "pi": "Vassupanayika"}, "retreat"),
    "sinhala_new_year": ("Sinhala and Tamil New Year", {"si": "සිංහල හා දෙමළ අලුත් අවුරුද්ද"}, "newyear"),
    "atawaka": ("Atawaka (8th-day uposatha)", {"si": "අටවක"}, "uposatha"),
    "amavaka": ("Amavaka (new-moon uposatha)", {"si": "අමාවක"}, "uposatha"),
    # --- Thailand, Laos, Cambodia
    "makha_bucha": ("Makha Bucha", {"th": "วันมาฆบูชา", "km": "ពិធីបុណ្យមាឃបូជា", "lo": "ບຸນມາຄະບູຊາ"}, "great"),
    "visakha_bucha": ("Visakha Bucha", {"th": "วันวิสาขบูชา", "km": "ពិធីបុណ្យវិសាខបូជា", "lo": "ບຸນວິສາຂະບູຊາ"}, "great"),
    "atthami_bucha": ("Atthami Bucha", {"th": "วันอัฐมีบูชา"}, "teacher"),
    "asanha_bucha": ("Asanha Bucha", {"th": "วันอาสาฬหบูชา", "lo": "ບຸນອາສາລະຫະບູຊາ"}, "great"),
    "khao_phansa": ("Khao Phansa (rains retreat begins)", {"th": "วันเข้าพรรษา", "lo": "ບຸນເຂົ້າພັນສາ", "km": "ចូលវស្សា"}, "retreat"),
    "ok_phansa": ("Ok Phansa (rains retreat ends)", {"th": "วันออกพรรษา", "lo": "ບຸນອອກພັນສາ", "km": "ចេញវស្សា"}, "retreat"),
    "tak_bat_devo": ("Tak Bat Devo (the Buddha's descent)", {"th": "ตักบาตรเทโว"}, "retreat"),
    "kathin": ("Kathin season begins", {"th": "ทอดกฐิน", "km": "កឋិនទាន", "lo": "ບຸນກະຖິນ"}, "retreat"),
    "loy_krathong": ("Loy Krathong", {"th": "ลอยกระทง"}, "folk"),
    "songkran": ("Songkran (Thai New Year)", {"th": "สงกรานต์"}, "newyear"),
    "khmer_new_year": ("Choul Chnam Thmey (Khmer New Year)", {"km": "ចូលឆ្នាំថ្មី"}, "newyear"),
    "lao_new_year": ("Boun Pi Mai (Lao New Year)", {"lo": "ບຸນປີໃໝ່"}, "newyear"),
    "pchum_ben": ("Pchum Ben (ancestors' festival)", {"km": "ភ្ជុំបិណ្ឌ"}, "ancestors"),
    "khao_padap_din": ("Boun Khao Padap Din", {"lo": "ບຸນຂ້າວປະດັບດິນ"}, "ancestors"),
    "khao_salak": ("Boun Khao Salak", {"lo": "ບຸນຂ້າວສະຫຼາກ"}, "ancestors"),
    "that_luang": ("Boun That Luang", {"lo": "ບຸນທາດຫຼວງ"}, "folk"),
    "wan_phra": ("Wan Phra (uposatha)", {"th": "วันพระ", "lo": "ວັນພະ", "km": "ថ្ងៃសីល"}, "uposatha"),
    # --- Myanmar
    "mm_kason": ("Full moon of Kason (Buddha Day)", {"my": "ကဆုန်လပြည့် ဗုဒ္ဓနေ့"}, "great"),
    "mm_waso": ("Full moon of Waso (Dhammacakka Day)", {"my": "ဝါဆိုလပြည့် ဓမ္မစကြာနေ့"}, "great"),
    "mm_thadingyut": ("Thadingyut (end of the rains)", {"my": "သီတင်းကျွတ်"}, "retreat"),
    "mm_tazaungdaing": ("Tazaungdaing", {"my": "တန်ဆောင်တိုင်"}, "retreat"),
    "mm_tabaung": ("Full moon of Tabaung (pagoda festivals)", {"my": "တပေါင်းလပြည့်"}, "great"),
    "mm_tabodwe": ("Htamane (Tabodwe full moon)", {"my": "ထမနဲ"}, "folk"),
    "mm_thingyan": ("Thingyan (water festival)", {"my": "သင်္ကြန်"}, "newyear"),
    "mm_new_year": ("Myanmar New Year's Day", {"my": "နှစ်ဆန်းတစ်ရက်"}, "newyear"),
    "ubote": ("Uposatha (u-bok nei)", {"my": "ဥပုသ်နေ့"}, "uposatha"),
    # --- East Asia (Chinese, Korean, Vietnamese names)
    "lunar_new_year": ("Lunar New Year", {"zh": "春节", "ko": "설날", "vi": "Tết Nguyên Đán", "ja": "旧正月"}, "newyear"),
    "maitreya": ("Birthday of Maitreya", {"zh": "弥勒菩萨圣诞", "vi": "Vía Đức Phật Di Lặc"}, "bodhisattva"),
    "renunciation": ("The Buddha's renunciation", {"zh": "释迦牟尼佛出家日", "ko": "출가재일", "vi": "Phật xuất gia"}, "great"),
    "nirvana": ("The Buddha's parinirvana", {"zh": "释迦牟尼佛涅槃日", "ko": "열반재일", "vi": "Phật nhập Niết bàn", "ja": "涅槃会"}, "great"),
    "guanyin_birth": ("Guanyin's birthday", {"zh": "观音菩萨圣诞", "vi": "Vía Quan Âm (đản sanh)"}, "bodhisattva"),
    "samantabhadra": ("Birthday of Samantabhadra", {"zh": "普贤菩萨圣诞", "vi": "Vía Bồ Tát Phổ Hiền"}, "bodhisattva"),
    "manjushri": ("Birthday of Manjushri", {"zh": "文殊菩萨圣诞", "vi": "Vía Bồ Tát Văn Thù"}, "bodhisattva"),
    "buddha_birthday": ("The Buddha's birthday", {"zh": "佛诞 · 浴佛节", "ko": "부처님오신날", "vi": "Lễ Phật Đản", "ja": "灌仏会"}, "great"),
    "summer_retreat": ("Summer retreat begins", {"zh": "结夏安居", "ko": "하안거 결제", "vi": "An cư kiết hạ"}, "retreat"),
    "guanyin_enlight": ("Guanyin's enlightenment", {"zh": "观音菩萨成道日", "vi": "Vía Quan Âm (thành đạo)"}, "bodhisattva"),
    "mahasthama": ("Birthday of Mahasthamaprapta", {"zh": "大势至菩萨圣诞"}, "bodhisattva"),
    "ullambana": ("Ullambana (ghost festival)", {"zh": "盂兰盆节", "ko": "백중", "vi": "Lễ Vu Lan", "ja": "旧盆"}, "ancestors"),
    "ksitigarbha": ("Birthday of Ksitigarbha", {"zh": "地藏菩萨圣诞", "vi": "Vía Bồ Tát Địa Tạng"}, "bodhisattva"),
    "guanyin_renun": ("Guanyin's renunciation", {"zh": "观音菩萨出家日", "vi": "Vía Quan Âm (xuất gia)"}, "bodhisattva"),
    "bhaisajyaguru": ("Birthday of the Medicine Buddha", {"zh": "药师佛圣诞", "vi": "Vía Phật Dược Sư"}, "bodhisattva"),
    "bodhidharma": ("Bodhidharma's memorial", {"zh": "达摩祖师圣诞"}, "teacher"),
    "winter_retreat": ("Winter retreat begins", {"ko": "동안거 결제"}, "retreat"),
    "amitabha": ("Birthday of Amitabha", {"zh": "阿弥陀佛圣诞", "vi": "Vía Phật A Di Đà"}, "bodhisattva"),
    "enlightenment": ("The Buddha's enlightenment (Bodhi Day)", {"zh": "释迦牟尼佛成道日 · 腊八", "ko": "성도재일", "vi": "Phật thành đạo", "ja": "成道会"}, "great"),
    "jizo_day": ("Ksitigarbha day (monthly, 18th)", {"ko": "지장재일"}, "monthly"),
    "gwaneum_day": ("Avalokitesvara day (monthly, 24th)", {"ko": "관음재일"}, "monthly"),
    "veg_day": ("Vegetarian fast day", {"zh": "斋日", "vi": "Ngày ăn chay", "ko": "재일"}, "fast"),
    # --- Japan (Gregorian)
    "shusho_e": ("Shusho-e (New Year services)", {"ja": "修正会"}, "newyear"),
    "nehan_e": ("Nehan-e (the Buddha's parinirvana)", {"ja": "涅槃会"}, "great"),
    "higan_spring": ("Spring Higan", {"ja": "春彼岸"}, "solar"),
    "hanamatsuri": ("Hanamatsuri (the Buddha's birthday)", {"ja": "花まつり · 灌仏会"}, "great"),
    "obon": ("Obon (Urabon-e)", {"ja": "お盆 · 盂蘭盆会"}, "ancestors"),
    "higan_autumn": ("Autumn Higan", {"ja": "秋彼岸"}, "solar"),
    "jodo_e": ("Jodo-e (the Buddha's enlightenment)", {"ja": "成道会"}, "great"),
    "joya": ("Joya no kane (New Year's Eve bells)", {"ja": "除夜の鐘"}, "newyear"),
    "jp_honen": ("Gyoki-e (Honen's memorial, Chion-in)", {"ja": "御忌大会"}, "teacher"),
    "jp_hoonko_nishi": ("Ho'onko (Shinran's memorial, Nishi Hongwanji)", {"ja": "御正忌報恩講"}, "teacher"),
    "jp_hoonko_higashi": ("Ho'onko (Shinran's memorial, Higashi Honganji)", {"ja": "報恩講"}, "teacher"),
    "jp_gotan_e": ("Gotan-e (Shinran's birthday)", {"ja": "降誕会"}, "teacher"),
    "jp_dogen": ("Dogen's memorial (Koso-ki)", {"ja": "高祖忌"}, "teacher"),
    "jp_daruma": ("Daruma-ki (Bodhidharma's memorial)", {"ja": "達磨忌"}, "teacher"),
    "jp_rinzai": ("Rinzai-ki (Linji's memorial)", {"ja": "臨済忌"}, "teacher"),
    "jp_nichiren_birth": ("Nichiren's birthday", {"ja": "宗祖御降誕会"}, "teacher"),
    "jp_oeshiki": ("Oeshiki (Nichiren's memorial)", {"ja": "御会式"}, "teacher"),
    "jp_kukai": ("Shomieku (Kukai's memorial)", {"ja": "正御影供"}, "teacher"),
    "jp_aoba": ("Aoba Matsuri (Kukai's birthday)", {"ja": "青葉まつり"}, "teacher"),
    "jp_saicho": ("Sange-e (Saicho's memorial)", {"ja": "山家会"}, "teacher"),
    # --- Tibet, Bhutan, Mongolia
    "losar": ("Losar (Tibetan New Year)", {"bo": "ལོ་གསར།"}, "newyear"),
    "monlam": ("Monlam Chenmo (Great Prayer Festival)", {"bo": "སྨོན་ལམ་ཆེན་མོ།"}, "great"),
    "chotrul": ("Chotrul Duchen (Day of Miracles)", {"bo": "ཆོ་འཕྲུལ་དུས་ཆེན།"}, "great"),
    "saga_dawa": ("Saga Dawa Duchen", {"bo": "ས་ག་ཟླ་བའི་དུས་ཆེན།"}, "great"),
    "zamling_chisang": ("Zamling Chisang (World Incense Day)", {"bo": "འཛམ་གླིང་སྤྱི་བསང་།"}, "folk"),
    "chokhor": ("Chokhor Duchen (First Teaching)", {"bo": "ཆོས་འཁོར་དུས་ཆེན།"}, "great"),
    "guru_rinpoche": ("Guru Rinpoche's birthday", {"bo": "གུ་རུ་རིན་པོ་ཆེའི་འཁྲུངས་སྐར།"}, "teacher"),
    "lhabab": ("Lhabab Duchen (Descent from heaven)", {"bo": "ལྷ་བབས་དུས་ཆེན།"}, "great"),
    "ganden_ngamcho": ("Ganden Ngamcho (Tsongkhapa's memorial)", {"bo": "དགའ་ལྡན་ལྔ་མཆོད།"}, "teacher"),
    "tib_medicine": ("Medicine Buddha day (8th)", {"bo": "སྨན་བླ།"}, "monthly"),
    "tib_guru": ("Guru Rinpoche day (10th, Tsechu)", {"bo": "ཚེས་བཅུ།"}, "monthly"),
    "tib_fullmoon": ("Full-moon day (15th, Amitabha)", {"bo": "བཅོ་ལྔ།"}, "monthly"),
    "tib_dakini": ("Dakini day (25th)", {"bo": "ཉེར་ལྔ།"}, "monthly"),
    "tib_newmoon": ("New-moon day (30th, Shakyamuni)", {"bo": "གནམ་གང་།"}, "monthly"),
    # --- India (Navayana)
    "dhammachakra": ("Dhammachakra Pravartan Din", {"hi": "धम्मचक्र प्रवर्तन दिन", "mr": "धम्मचक्र प्रवर्तन दिन"}, "teacher"),
    "ambedkar_jayanti": ("Ambedkar Jayanti", {"hi": "आंबेडकर जयंती"}, "teacher"),
}

# spellings in non-Latin scripts not checked against a published reference (shown with a dagger)
UNVERIFIED = {
    ("vas_begins", "si"), ("sinhala_new_year", "si"), ("atawaka", "si"), ("amavaka", "si"),
    ("makha_bucha", "km"), ("visakha_bucha", "km"), ("makha_bucha", "lo"), ("visakha_bucha", "lo"),
    ("asanha_bucha", "lo"), ("khao_phansa", "lo"), ("ok_phansa", "lo"), ("khao_phansa", "km"), ("ok_phansa", "km"),
    ("kathin", "km"), ("kathin", "lo"), ("wan_phra", "lo"), ("wan_phra", "km"), ("lao_new_year", "lo"),
    ("khao_padap_din", "lo"), ("khao_salak", "lo"), ("that_luang", "lo"),
    ("mm_kason", "my"), ("mm_waso", "my"), ("mm_tabaung", "my"), ("mm_new_year", "my"), ("ubote", "my"),
    ("winter_retreat", "ko"), ("summer_retreat", "ko"), ("jizo_day", "ko"), ("gwaneum_day", "ko"),
    ("zamling_chisang", "bo"), ("guru_rinpoche", "bo"), ("tib_medicine", "bo"), ("tib_guru", "bo"),
    ("tib_fullmoon", "bo"), ("tib_dakini", "bo"), ("tib_newmoon", "bo"), ("monlam", "bo"),
    ("jp_kukai", "ja"), ("jp_saicho", "ja"), ("jp_nichiren_birth", "ja"), ("jp_honen", "ja"),
}

POYA_KEYS = ["poya_bak", "poya_vesak", "poya_poson", "poya_esala", "poya_nikini", "poya_binara", "poya_vap",
             "poya_il", "poya_unduvap", "poya_duruthu", "poya_navam", "poya_medin"]

GB = "General background: R. E. Buswell and D. S. Lopez, The Princeton Dictionary of Buddhism (2014)"

EXPLAIN = {
    "poya_vesak": ("The full moon of Vesak (Vesakha), the most sacred day of the Theravada year. Tradition "
                   "holds that the Buddha was born, attained awakening and passed into final nirvana on this "
                   "full moon. In 1999 the United Nations recognised the Day of Vesak, the full moon of May.",
                   GB + "; UN General Assembly resolution 54/115 (1999)"),
    "poya_poson": ("Poson commemorates the arrival of the monk Mahinda, son of the emperor Ashoka, at Mihintale "
                   "in the 3rd century BCE, which the Sri Lankan chronicles (Dipavamsa, Mahavamsa) take as the "
                   "beginning of Buddhism on the island.", GB + "; Mahavamsa, ch. 13-14"),
    "poya_esala": ("The full moon of Asalha. Tradition holds that the Buddha preached his first sermon, the "
                   "Turning of the Wheel of Dhamma, at the Deer Park near Varanasi on this day; the rains "
                   "retreat (vassa) begins the next day. In Kandy the Esala Perahera procession of the Tooth "
                   "Relic is held in this month.", GB + "; Dhammacakkappavattana Sutta (SN 56.11)"),
    "poya_navam": ("Navam (Magha) full moon: tradition holds that 1,250 arahants gathered before the Buddha "
                   "unbidden, and that he recited the Ovada Patimokkha and named Sariputta and Moggallana his "
                   "chief disciples. In Thailand and Laos it is Makha Bucha; in Colombo the Navam Perahera.",
                   GB),
    "poya_duruthu": ("Duruthu commemorates, in the Sri Lankan chronicles, the Buddha's first visit to the island "
                     "at Mahiyangana; the Kelaniya Duruthu Perahera is held at this time.", GB + "; Mahavamsa, ch. 1"),
    "poya_medin": ("Medin recalls the Buddha's first return to Kapilavatthu, his father's city, after his "
                   "awakening.", GB),
    "poya_bak": ("Bak recalls, in the Sri Lankan chronicles, the Buddha's second visit to the island, at "
                 "Nagadipa, to settle a dispute between two Naga kings.", GB + "; Mahavamsa, ch. 1"),
    "poya_nikini": ("Nikini recalls the First Council at Rajagaha, held after the Buddha's death to recite his "
                    "teaching. Monks who could not enter the rains retreat on Esala may enter it at Nikini.", GB),
    "poya_binara": ("Binara recalls the founding of the order of nuns (bhikkhuni), when the Buddha's foster-mother "
                    "Mahapajapati Gotami was ordained.", GB),
    "poya_vap": ("Vap marks the end of the three-month rains retreat (pavarana) and opens the month in which "
                 "the kathina robe may be offered to monasteries.", GB),
    "poya_il": ("Il recalls the Buddha sending out his first sixty arahant disciples to teach 'for the good of "
                "the many'. It closes the kathina season.", GB + "; Vinaya, Mahavagga I.11"),
    "poya_unduvap": ("Unduvap recalls the arrival of the nun Sanghamitta, Ashoka's daughter, with a sapling of "
                     "the Bodhi tree, planted at Anuradhapura, and the founding of the order of nuns in Sri Lanka.",
                     GB + "; Mahavamsa, ch. 18-19"),
    "poya_adhi": ("An extra (adhi) lunar month, added about every third year to keep the lunar months in step "
                  "with the Sun. Its full moon is also a poya day.", GB),
    "vas_begins": ("Monks enter the rains retreat (vassa) on the day after the Asalha full moon and stay in one "
                   "monastery for three months; lay people often take extra precepts in this season.", GB),
    "sinhala_new_year": ("The Sinhala and Tamil New Year, when the Sun enters sidereal Aries (Mesha). The "
                         "astrologers fix the auspicious times; the public holidays are 13 and 14 April.", GB),
    "atawaka": ("The eighth day of the waxing or waning moon, a lesser uposatha day on which lay people may "
                "keep the eight precepts and visit the temple.", GB + "; Anguttara Nikaya 8.41-43"),
    "amavaka": ("The new-moon uposatha day. Monks recite the Patimokkha rule on the new and full moon.", GB),
    "wan_phra": ("Wan Phra, the uposatha or 'monk's day', on the 8th and 15th day of the waxing moon and the "
                 "8th and last day of the waning moon. Lay people visit the temple and may keep eight precepts.",
                 GB),
    "makha_bucha": ("Makha Bucha, the full moon of the third lunar month (the fourth in a year with a second "
                    "eighth month): tradition holds that 1,250 arahants gathered before the Buddha unbidden and "
                    "heard the Ovada Patimokkha. Thailand made it a public holy day in 1851.", GB),
    "visakha_bucha": ("Visakha Bucha, the full moon of the sixth lunar month (the seventh in a year with a "
                      "second eighth month): the Buddha's birth, awakening and final nirvana. Candle-lit "
                      "processions circle the temple three times (wian thian).", GB),
    "atthami_bucha": ("Atthami Bucha, the eighth day of the waning moon after Visakha Bucha, recalls the "
                      "cremation of the Buddha's body at Kusinara.", GB + "; Mahaparinibbana Sutta (DN 16)"),
    "asanha_bucha": ("Asanha Bucha, the full moon of the eighth month (the second eighth in a leap year): the "
                     "first sermon at the Deer Park, which made the first monk, and so the 'Triple Gem' complete.",
                     GB),
    "khao_phansa": ("The rains retreat begins on the first day of the waning moon of the eighth month. Laypeople "
                    "give candles and rain-bathing cloths to the monasteries.", GB),
    "ok_phansa": ("The end of the rains retreat (pavarana), the full moon of the eleventh month; the monks invite "
                  "each other's correction.", GB),
    "tak_bat_devo": ("The day after Ok Phansa, Thai temples hold a great alms round recalling the Buddha's descent "
                     "from the Tavatimsa heaven, where he had spent the rains teaching his mother.", GB),
    "kathin": ("For a month after the end of the rains, lay people may offer the kathina robe-cloth to a "
               "monastery whose monks kept the retreat; the ceremony is held once per monastery per year.",
               GB + "; Vinaya, Mahavagga VII"),
    "loy_krathong": ("Loy Krathong, on the full moon of the twelfth month, is a Thai festival of floating lamps on "
                     "rivers. Buddhist tellings link it to honouring the Buddha's footprint or to letting go of "
                     "wrongdoing; it is a cultural festival rather than a canonical holy day.", GB),
    "songkran": ("Songkran, the traditional new year when the Sun enters sidereal Aries; since 1940 the official "
                 "Thai year begins on 1 January, and the Songkran holidays are fixed on 13-15 April. Merit-making "
                 "and the bathing of Buddha images are central.", GB),
    "khmer_new_year": ("The Khmer New Year, three days in mid-April when the Sun enters sidereal Aries, with "
                       "sand stupas built at the temples and Buddha images bathed.", GB),
    "lao_new_year": ("Boun Pi Mai, the Lao New Year in mid-April, with the washing of Buddha images.", GB),
    "pchum_ben": ("Pchum Ben, the fifteen days ending on the new moon of the tenth month, when Cambodians bring "
                  "food to the monks for the sake of their dead relatives.", GB),
    "khao_padap_din": ("Boun Khao Padap Din, at the new moon of the ninth month, when Lao families leave small "
                       "parcels of food for the spirits of the dead.", GB),
    "khao_salak": ("Boun Khao Salak, at the full moon of the tenth month, when Lao families offer food baskets to "
                   "the monks, assigned by lot, for the dead.", GB),
    "that_luang": ("The festival of Pha That Luang in Vientiane, the great stupa of Laos, at the full moon of the "
                   "twelfth month.", GB),
    "mm_kason": ("The full moon of Kason, Myanmar's Buddha Day: the birth, awakening and final nirvana of the "
                 "Buddha. People pour water on Bodhi trees at the pagodas.", GB),
    "mm_waso": ("The full moon of Waso (the second Waso in a year with an extra month): the first sermon, "
                "Dhammacakka Day; the rains retreat begins and robes are offered to the monks.", GB),
    "mm_thadingyut": ("Thadingyut, the full moon that ends the rains retreat, is a three-day festival of lights "
                      "recalling the Buddha's descent from the Tavatimsa heaven.", GB),
    "mm_tazaungdaing": ("Tazaungdaing, the full moon of Tazaungmon, ends the kathina season; robes are woven "
                        "overnight (matho thingan) and lanterns lit.", GB),
    "mm_tabaung": ("The full moon of Tabaung, the last month of the year: the season of the great pagoda "
                   "festivals, among them the Shwedagon festival in Yangon.", GB),
    "mm_tabodwe": ("Htamane, at the full moon of Tabodwe, when sticky rice with sesame, peanuts and ginger is "
                   "cooked together and offered to the monks.", GB),
    "mm_thingyan": ("Thingyan, the water festival of the new year, from the day the Sun is reckoned to begin its "
                    "passage into the new year (akya) to the day it arrives (atat).", GB),
    "mm_new_year": ("The first day of the Myanmar year, the day after Thingyan atat.", GB),
    "ubote": ("Uposatha days (u-bok nei) on the 8th, 15th and 23rd day of the month and on its last day. Devout "
              "lay people keep eight precepts and go to the monastery.", GB),
    "lunar_new_year": ("The first day of the lunar year, when temples are crowded with people burning incense "
                       "and praying for the year ahead.", GB),
    "maitreya": ("The birthday of Maitreya, the Buddha of the future, kept on the first day of the year; in "
                 "China he is often shown as the laughing Budai.", GB),
    "renunciation": ("The day on which the Bodhisattva left his father's palace to seek awakening (8th of the "
                     "2nd month); one of Korea's four great days.", GB),
    "nirvana": ("The Buddha's final nirvana at Kusinara, kept on the 15th of the 2nd month in East Asia "
                "(15 February in Japan).", GB),
    "guanyin_birth": ("The first of the three annual festivals of Guanyin (Avalokitesvara), the bodhisattva of "
                      "compassion: her birthday on the 19th of the 2nd month. The 6th and 9th months mark her "
                      "awakening and her renunciation.", GB),
    "samantabhadra": ("The birthday of the bodhisattva Samantabhadra, patron of Mount Emei.", GB),
    "manjushri": ("The birthday of the bodhisattva of wisdom, Manjushri, patron of Mount Wutai.", GB),
    "buddha_birthday": ("The Buddha's birthday. China, Korea and Japan's old calendar keep the 8th of the 4th "
                        "month; Vietnam keeps the 15th (Phat Dan). Images of the infant Buddha are bathed with "
                        "sweet tea or water (yufo), and in Korea lanterns are hung. In Taiwan the national day is "
                        "the second Sunday of May; in Japan, Hanamatsuri is 8 April.", GB),
    "summer_retreat": ("Monks and nuns begin the three-month summer retreat (anju), usually from the 16th of the "
                       "4th month (Korea counts from the 15th).", GB),
    "guanyin_enlight": ("Guanyin's awakening, kept on the 19th of the 6th month.", GB),
    "mahasthama": ("The birthday of Mahasthamaprapta, who with Guanyin attends Amitabha.", GB),
    "ullambana": ("Ullambana, the 15th of the 7th month, from the story of Maudgalyayana saving his mother from "
                  "suffering by offering to the monks at the end of the retreat. Offerings are made for ancestors "
                  "and hungry ghosts; Vietnam keeps it as Vu Lan, Korea as Baekjung, Japan as Obon.",
                  GB + "; Ullambana Sutra (T. 685)"),
    "ksitigarbha": ("The birthday of Ksitigarbha (Dizang, Jizo), the bodhisattva who vowed to empty the hells, "
                    "on the last day of the 7th month.", GB),
    "guanyin_renun": ("Guanyin's renunciation, kept on the 19th of the 9th month.", GB),
    "bhaisajyaguru": ("The birthday of Bhaisajyaguru, the Medicine Buddha, on the last day of the 9th month.", GB),
    "bodhidharma": ("The memorial of Bodhidharma, the Indian monk revered as the first patriarch of Chan (Zen).", GB),
    "winter_retreat": ("Korean monasteries begin the three-month winter retreat (dongangeo) on the 15th of the "
                       "10th month.", GB),
    "amitabha": ("The birthday of Amitabha, the Buddha of the Pure Land of the West, on the 17th of the 11th "
                 "month.", GB),
    "enlightenment": ("The Buddha's awakening under the Bodhi tree, kept on the 8th of the 12th month; in China "
                      "with laba porridge, in Japan as Jodo-e on 8 December, and by many Zen and Western "
                      "communities as Bodhi Day.", GB),
    "jizo_day": ("Korean temples hold Jijang (Ksitigarbha) services on the 18th of every lunar month.", GB),
    "gwaneum_day": ("Korean temples hold Gwaneum (Avalokitesvara) services on the 24th of every lunar month.", GB),
    "veg_day": ("Lay Buddhists in China and Vietnam may keep a vegetarian fast on set days of each lunar month: "
                "the 1st and 15th; or six days (8, 14, 15, 23 and the last two days); or ten days (also the 1st, "
                "18th, 24th and 28th).", GB),
    "shusho_e": ("Shusho-e, the New Year services of Japanese temples, held in the first days of January.", GB),
    "nehan_e": ("Nehan-e, the memorial of the Buddha's final nirvana on 15 February; temples hang paintings of the "
                "reclining Buddha.", GB),
    "higan_spring": ("Higan, the seven days centred on the spring equinox: families visit graves and temples hold "
                     "services. The name means 'the other shore', awakening.", GB),
    "higan_autumn": ("Higan, the seven days centred on the autumn equinox.", GB),
    "hanamatsuri": ("Hanamatsuri (Kanbutsu-e), the Buddha's birthday on 8 April: small images of the infant Buddha "
                    "in a flower shrine are bathed with sweet hydrangea tea.", GB),
    "obon": ("Obon, the festival of the ancestors, whose spirits are welcomed home with fires and lanterns and "
             "sent off again; Bon odori dances are held. Its date depends on the region.", GB),
    "jodo_e": ("Jodo-e (Rohatsu), the Buddha's awakening, on 8 December; Zen monasteries end a week of intensive "
               "meditation (rohatsu sesshin) on this day.", GB),
    "joya": ("On New Year's Eve temple bells are rung 108 times, for the 108 afflictions.", GB),
    "jp_honen": ("Gyoki, the memorial of Honen (1133-1212), founder of the Jodo school, held at Chion-in in "
                 "Kyoto on 18-25 April.", GB),
    "jp_hoonko_nishi": ("Ho'onko, the memorial of Shinran (1173-1263), founder of Jodo Shinshu, held at Nishi "
                        "Hongwanji on 9-16 January.", GB),
    "jp_hoonko_higashi": ("Ho'onko, the memorial of Shinran, held at Higashi Honganji on 21-28 November.", GB),
    "jp_gotan_e": ("Gotan-e, Shinran's birthday, kept on 21 May.", GB),
    "jp_dogen": ("Koso-ki, the memorial of Dogen (1200-1253), founder of Soto Zen in Japan, kept on 29 September.",
                 GB),
    "jp_daruma": ("Daruma-ki, the memorial of Bodhidharma, kept by Zen temples on 5 October.", GB),
    "jp_rinzai": ("Rinzai-ki, the memorial of Linji Yixuan (d. 866), founder of the Rinzai line, kept on 10 January.",
                  GB),
    "jp_nichiren_birth": ("The birthday of Nichiren (1222-1282), kept on 16 February.", GB),
    "jp_oeshiki": ("Oeshiki, the memorial of Nichiren, kept on 13 October; at Ikegami Honmon-ji, where he died, "
                   "a lantern procession is held on the night of the 12th.", GB),
    "jp_kukai": ("Shomieku, the memorial of Kukai (Kobo Daishi, 774-835), founder of Shingon, on 21 March; "
                 "Shingon temples also keep the 21st of every month.", GB),
    "jp_aoba": ("Aoba Matsuri, Kukai's birthday, celebrated on 15 June on Mount Koya.", GB),
    "jp_saicho": ("Sange-e, the memorial of Saicho (767-822), founder of Tendai in Japan, on 4 June at "
                  "Enryaku-ji.", GB),
    "losar": ("Losar, the Tibetan New Year, the first day of the first month, followed by two more days of "
              "celebration. In a year that begins with a leap month, Losar is the first day of the leap month.",
              GB + "; S. Janson, Tibetan calendar mathematics (2007), section 8"),
    "monlam": ("Monlam Chenmo, the Great Prayer Festival founded by Tsongkhapa in Lhasa in 1409, from the 4th to "
               "the 15th of the first month (12 days here, from the 4th).", GB),
    "chotrul": ("Chotrul Duchen, the 15th of the first month, ends the fifteen days in which, tradition holds, "
                "the Buddha displayed miracles at Shravasti. Butter sculptures are displayed.", GB),
    "saga_dawa": ("Saga Dawa Duchen, the full moon of the fourth month: the Buddha's birth, awakening and final "
                  "nirvana. The whole month, Saga Dawa, is a time of merit-making.", GB),
    "zamling_chisang": ("Zamling Chisang, the 15th of the fifth month, a day of incense offerings for the world.",
                        GB),
    "chokhor": ("Chokhor Duchen, the 4th of the sixth month: the Buddha's first teaching at Sarnath.", GB),
    "guru_rinpoche": ("The birthday of Padmasambhava (Guru Rinpoche) on the 10th of the sixth (monkey) month, "
                      "kept especially by the Nyingma. Bhutan keeps it on the 10th of its fifth month.", GB),
    "lhabab": ("Lhabab Duchen, the 22nd of the ninth month: the Buddha's descent from the heaven of the Thirty-three, "
               "where he had taught his mother.", GB),
    "ganden_ngamcho": ("Ganden Ngamcho, the 25th of the tenth month: the memorial of Tsongkhapa (1357-1419), "
                       "founder of the Gelug, with butter lamps lit on roofs and windows.", GB),
    "tib_medicine": ("The 8th of each month, often given to the Medicine Buddha and to Tara.", GB),
    "tib_guru": ("The 10th of each month (Tsechu), given to Guru Rinpoche.", GB),
    "tib_fullmoon": ("The full-moon day (15th), given to Amitabha.", GB),
    "tib_dakini": ("The 25th of each month, Dakini day.", GB),
    "tib_newmoon": ("The new-moon day (30th), given to Shakyamuni.", GB),
    "dhammachakra": ("On 14 October 1956, in Nagpur, B. R. Ambedkar and several hundred thousand followers took "
                     "the Three Refuges and Ambedkar's 22 vows. Navayana Buddhists mark the day there each year "
                     "(also on the Hindu calendar's Vijayadashami of that year).", GB),
    "ambedkar_jayanti": ("The birthday of B. R. Ambedkar, 14 April 1891, kept by Navayana Buddhists.", GB),
}


def native(key: str, lang: str) -> str:
    """The name in the given script, with a dagger if the spelling is unverified."""
    n = FEASTS.get(key, ("", {}, ""))[1].get(lang, "")
    if n and (key, lang) in UNVERIFIED:
        n += " †"
    return n


def make(key: str, d: date, lang: str = "", note: str = "", days: int = 1, name: str | None = None) -> Obs:
    en, names, kind = FEASTS[key]
    nat = native(key, lang) if lang else ""
    if lang and not nat:
        for alt in ("pi", "si", "th", "my", "zh", "bo", "ja"):
            if alt in names:
                nat, lang = native(key, alt), alt
                break
    return Obs(d, key, name or en, nat, lang, kind, note, days)


# ------------------------------------------------------------------------------------------------- per calendar
def theravada(cal: tv.TheravadaCalendar, start: date, end: date, opts: dict) -> list[Obs]:
    out = []
    for d, k, m in cal.uposatha_between(start - timedelta(days=2), end):
        if k == 15:
            key = "poya_adhi" if m.adhi else POYA_KEYS[m.sign]
            en, si = m.sinhala
            out.append(make(key, d, "si", note=f"{m.pali} full moon", name=f"{en} Poya"))
            if m.sign == 3 and not m.adhi:
                out.append(make("vas_begins", d + timedelta(days=1), "si"))
        elif opts.get("uposatha", True):
            out.append(make("amavaka" if k == 30 else "atawaka", d, "si",
                            note="bright half" if k == 8 else ("dark half" if k == 23 else "")))
    if opts.get("new_year", True):
        for y in range(start.year, end.year + 1):
            for t, r in sky_engine.event_pairs("sankranti"):
                if r == 0 and t.year == y:
                    from zoneinfo import ZoneInfo
                    loc = t.astimezone(ZoneInfo(cal.place["tz"]))
                    out.append(make("sinhala_new_year", loc.date(), "si",
                                    note=f"Sun enters sidereal Aries at {loc:%H:%M} local time"))
    return [o for o in out if start <= o.date <= end]


def thai(cal: thc.ThaiCalendar, start: date, end: date, opts: dict) -> list[Obs]:
    v = cal.variant
    lang = {"thai": "th", "lao": "lo", "khmer": "km"}[v]
    out = []
    for y in range(start.year, end.year + 2):
        if not thc.START_YEAR <= y <= thc.END_YEAR:
            continue

        def on(month, day, key, **kw):
            m, second = cal.holy_month(y, month)
            out.append(make(key, cal.observed(y, m, day, second), lang, **kw))
        on(3, 15, "makha_bucha")
        on(6, 15, "visakha_bucha")
        if v == "thai":
            on(6, 23, "atthami_bucha")
        on(8, 15, "asanha_bucha")
        on(8, 16, "khao_phansa")
        out.append(make("ok_phansa", cal.observed(y, 11, 15), lang))
        if v == "thai":
            out.append(make("tak_bat_devo", cal.observed(y, 11, 16), lang))
        out.append(make("kathin", cal.observed(y, 11, 16), lang, days=30, note="for one month"))
        if v == "thai":
            out.append(make("loy_krathong", cal.observed(y, 12, 15), lang))
            out.append(make("songkran", date(y, 4, 13), lang, days=3, note="13-15 April (fixed)"))
        elif v == "lao":
            out.append(make("khao_padap_din", cal.observed(y, 9, 29), lang))
            out.append(make("khao_salak", cal.observed(y, 10, 15), lang))
            out.append(make("that_luang", cal.observed(y, 12, 15), lang))
            out.append(make("lao_new_year", date(y, 4, 14), lang, days=3, note="14-16 April"))
        else:
            pb = cal.observed(y, 10, 30)
            out.append(make("pchum_ben", pb - timedelta(days=14), lang, days=15, note=f"ends {pb:%d %b}"))
            out.append(make("khmer_new_year", date(y, 4, 14), lang, days=3, note="about 13-16 April"))
        if opts.get("uposatha", True):
            for rec in cal.year_months(y):
                for d, what in cal.uposatha(rec):
                    out.append(make("wan_phra", d, lang, note=what))
    seen, res = set(), []
    for o in sorted(out, key=lambda o: o.date):
        if start <= o.date <= end and (o.key, o.date) not in seen:
            seen.add((o.key, o.date))
            res.append(o)
        elif o.date < start <= o.end and o.days > 1 and (o.key, o.date) not in seen:
            seen.add((o.key, o.date))
            res.append(o)
    return res


def myanmar(cal: mc.MyanmarCalendar, start: date, end: date, opts: dict) -> list[Obs]:
    out = []
    my0 = cal.from_gregorian(start).my
    my1 = cal.from_gregorian(end).my
    for my in range(my0, my1 + 2):
        for mm, key in ((2, "mm_kason"), (4, "mm_waso"), (7, "mm_thadingyut"), (8, "mm_tazaungdaing"),
                        (11, "mm_tabodwe"), (12, "mm_tabaung")):
            d = cal.full_moon(my, mm)
            if key == "mm_thadingyut":
                out.append(make(key, d - timedelta(days=1), "my", days=3, note="14th waxing to 1st waning"))
            else:
                out.append(make(key, d, "my"))
        th = mc.thingyan(my)
        akyo = mc.to_date(th["akyo"])
        atat = mc.to_date(th["atat"])
        out.append(make("mm_thingyan", akyo, "my", days=(atat - akyo).days + 1, note=f"akyo {akyo:%d %b}, "
                        f"akya {mc.to_date(th['akya']):%d %b}, atat {atat:%d %b}"))
        out.append(make("mm_new_year", mc.to_date(th["new_year"]), "my"))
    if opts.get("uposatha", True):
        d = start
        while d <= end:
            m = cal.from_gregorian(d)
            if mc.cal_sabbath(m.md, m.mm, m.myt) == 1:
                out.append(make("ubote", d, "my", note=mc.PHASES[m.phase][0] if m.phase in (1, 3)
                                else f"{mc.PHASES[m.phase][0]} 8"))
            d += timedelta(days=1)
    return sorted([o for o in out if start <= o.date <= end or (o.date < start <= o.end)], key=lambda o: o.date)


# East Asian lunar holy days: (month, day, key, variants that keep it)
EA_DAYS = [
    (1, 1, "lunar_new_year", {"china", "korea", "vietnam", "japan"}),
    (1, 1, "maitreya", {"china", "vietnam"}),
    (2, 8, "renunciation", {"china", "korea", "vietnam"}),
    (2, 15, "nirvana", {"china", "korea", "vietnam", "japan"}),
    (2, 19, "guanyin_birth", {"china", "vietnam"}),
    (2, 21, "samantabhadra", {"china", "vietnam"}),
    (4, 4, "manjushri", {"china", "vietnam"}),
    (4, 8, "buddha_birthday", {"china", "korea", "japan"}),
    (4, 15, "buddha_birthday", {"vietnam"}),
    (4, 15, "summer_retreat", {"korea"}),
    (4, 16, "summer_retreat", {"china", "vietnam"}),
    (6, 19, "guanyin_enlight", {"china", "vietnam"}),
    (7, 13, "mahasthama", {"china"}),
    (7, 15, "ullambana", {"china", "korea", "vietnam", "japan"}),
    (7, 30, "ksitigarbha", {"china", "vietnam"}),
    (9, 19, "guanyin_renun", {"china", "vietnam"}),
    (9, 30, "bhaisajyaguru", {"china", "vietnam"}),
    (10, 5, "bodhidharma", {"china"}),
    (10, 15, "winter_retreat", {"korea"}),
    (11, 17, "amitabha", {"china", "vietnam"}),
    (12, 8, "enlightenment", {"china", "korea", "vietnam", "japan"}),
]
VEG_DAYS = {"none": (), "two": (1, 15), "six": (8, 14, 15, 23, -2, -1), "ten": (1, 8, 14, 15, 18, 23, 24, 28, -2, -1)}
EA_LANG = {"china": "zh", "korea": "ko", "vietnam": "vi", "japan": "ja"}


def eastasian(cal: ea.EastAsianCalendar, start: date, end: date, opts: dict) -> list[Obs]:
    v = cal.variant
    lang = EA_LANG[v]
    out = []
    for y in range(start.year - 1, end.year + 1):
        for m, d, key, vs in EA_DAYS:
            if v in vs:
                g = cal.observed(y, m, d)
                if g:
                    o = make(key, g, lang)
                    if key == "ullambana" and v == "japan":
                        o = make("ullambana", g - timedelta(days=2), lang, days=3, note="lunar Obon, 13th-15th")
                    out.append(o)
    rng = []
    d = start - timedelta(days=1)
    while d <= end:
        rng.append(d)
        d += timedelta(days=1)
    veg = VEG_DAYS.get(opts.get("veg", "none"), ())
    for d in rng:
        if not cal.covers(d):
            continue
        ld = cal.from_gregorian(d)
        n = cal.month_of(d)["length"]
        if veg and (ld.day in veg or (ld.day - n - 1) in veg):
            out.append(make("veg_day", d, lang, note=f"{'leap ' if ld.leap else ''}{ld.month}/{ld.day}"))
        if v == "korea" and opts.get("monthly", True):
            if ld.day == 18:
                out.append(make("jizo_day", d, lang))
            if ld.day == 24:
                out.append(make("gwaneum_day", d, lang))
    if opts.get("terms", False):
        for d, k in ea.solar_terms_between(v, start, end):
            py, zh, en = ea.TERMS[k]
            out.append(Obs(d, f"term_{k}", f"{en} ({py})", zh, "zh", "solar"))
    return sorted([o for o in out if start <= o.date <= end or (o.date < start <= o.end)], key=lambda o: o.date)


JP_SECT_DAYS = {
    "jodo": [((4, 18), "jp_honen", 8)],
    "shin_nishi": [((1, 9), "jp_hoonko_nishi", 8), ((5, 21), "jp_gotan_e", 1)],
    "shin_higashi": [((11, 21), "jp_hoonko_higashi", 8), ((5, 21), "jp_gotan_e", 1)],
    "soto": [((9, 29), "jp_dogen", 1), ((10, 5), "jp_daruma", 1)],
    "rinzai": [((1, 10), "jp_rinzai", 1), ((10, 5), "jp_daruma", 1)],
    "nichiren": [((2, 16), "jp_nichiren_birth", 1), ((10, 13), "jp_oeshiki", 1)],
    "shingon": [((3, 21), "jp_kukai", 1), ((6, 15), "jp_aoba", 1)],
    "tendai": [((6, 4), "jp_saicho", 1)],
}
JP_SECTS = {"all": "All Japanese schools", "jodo": "Jodo-shu", "shin_nishi": "Jodo Shinshu (Nishi Hongwanji)",
            "shin_higashi": "Jodo Shinshu (Higashi Honganji)", "soto": "Soto Zen", "rinzai": "Rinzai Zen",
            "nichiren": "Nichiren-shu", "shingon": "Shingon", "tendai": "Tendai", "none": "Common days only"}


def japanese(cal: jc.JapaneseCalendar, start: date, end: date, opts: dict) -> list[Obs]:
    out = []
    lunar = ea.calendar("japan")
    for y in range(start.year - 1, end.year + 1):
        out.append(make("shusho_e", date(y, 1, 1), "ja", days=3))
        out.append(make("nehan_e", date(y, 2, 15), "ja"))
        for spring, key in ((True, "higan_spring"), (False, "higan_autumn")):
            h = jc.higan(y, spring)
            if h:
                out.append(make(key, h[0], "ja", days=7, note=f"equinox day {h[1]:%d %b} (JST)"))
        out.append(make("hanamatsuri", date(y, 4, 8), "ja"))
        ob = cal.obon
        if ob == "lunar":
            g = lunar.observed(y, 7, 13)
            if g:
                out.append(make("obon", g, "ja", days=3, note="old calendar, 7th month 13-15"))
        else:
            out.append(make("obon", date(y, 7 if ob == "july" else 8, 13), "ja", days=4))
        out.append(make("jodo_e", date(y, 12, 8), "ja"))
        out.append(make("joya", date(y, 12, 31), "ja"))
        sect = opts.get("jp_sect", "all")
        sects = list(JP_SECT_DAYS) if sect == "all" else ([sect] if sect in JP_SECT_DAYS else [])
        seen = set()
        for s in sects:
            for (mo, da), key, n in JP_SECT_DAYS[s]:
                if key not in seen:
                    seen.add(key)
                    out.append(make(key, date(y, mo, da), "ja", days=n))
    return sorted([o for o in out if start <= o.date <= end or (o.date < start <= o.end)], key=lambda o: o.date)


TIB_DAYS = [(1, 4, "monlam", {"gelug"}, 12), (1, 15, "chotrul", None, 1), (4, 15, "saga_dawa", None, 1),
            (5, 15, "zamling_chisang", None, 1), (6, 4, "chokhor", None, 1), (6, 10, "guru_rinpoche", None, 1),
            (9, 22, "lhabab", None, 1), (10, 25, "ganden_ngamcho", {"gelug"}, 1)]
TIB_MONTHLY = [(8, "tib_medicine"), (10, "tib_guru"), (15, "tib_fullmoon"), (25, "tib_dakini"), (30, "tib_newmoon")]


def tibetan(cal: tib.TibetanCalendar, start: date, end: date, opts: dict) -> list[Obs]:
    out = []
    school = opts.get("tib_school", "all")
    for y in range(start.year - 1, end.year + 1):
        out.append(make("losar", cal.losar(y), "bo", days=3, note=tib.year_name(y)[0] + " year"))
        for m, d, key, schools, n in TIB_DAYS:
            if schools and school not in schools and school != "all":
                continue
            out.append(make(key, cal.observed(y, m, d), "bo", days=n))
    if opts.get("monthly", True):
        d = start
        while d <= end:
            t = cal.from_gregorian(d)
            for day, key in TIB_MONTHLY:
                if t.day == day and not t.leap_day:
                    out.append(make(key, d, "bo"))
            d += timedelta(days=1)
    return sorted([o for o in out if start <= o.date <= end or (o.date < start <= o.end)], key=lambda o: o.date)


def navayana(start: date, end: date) -> list[Obs]:
    out = []
    for y in range(start.year, end.year + 1):
        out.append(make("ambedkar_jayanti", date(y, 4, 14), "hi"))
        out.append(make("dhammachakra", date(y, 10, 14), "hi"))
    return [o for o in out if start <= o.date <= end]
