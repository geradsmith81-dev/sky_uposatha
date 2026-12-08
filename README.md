# Sky Uposatha · 𑀉𑀧𑁄𑀲𑀣

The Buddhist calendars of **Theravada, Mahayana and Vajrayana**, from NASA JPL astronomy (DE440s via Skyfield).

- **A school switch** (Theravada, Mahayana, Vajrayana) sets the calendar shown first; every calendar can be chosen under any school.
- **Six calendars:**
  - **Sinhala poya**: Sri Lanka's uposatha days from JPL (full-moon poya, atawaka, amavaka), months named by the Sun's sidereal signs, with extra (adhi) months. Official poya dates for 2003–2027; the JPL model gives the official day 301 times in 309.
  - **Thai lunar**, with Lao and Khmer variants: Makha, Visakha and Asanha Bucha, the rains retreat and Wan Phra, 1914–2157.
  - **Myanmar**: the arithmetic calendar with watat years, Thingyan and the uposatha days.
  - **East Asian lunar** from JPL new moons and solar terms at China's, Korea's or Vietnam's meridian: the days of buddhas and bodhisattvas, Ullambana, vegetarian days.
  - **Japanese**: the temple year on the Gregorian calendar, with Higan from the JPL equinoxes and each school's founders' days.
  - **Tibetan**, Phugpa or Tsurphu: the Kalacakra almanac with skipped and doubled days, Losar, the four Düchen, the monthly days.
- **Traditions page**: Sri Lankan, Thai, Lao, Cambodian, Myanmar and Western Theravada; Chinese, Korean, Vietnamese and the Japanese schools; Gelug, Nyingma, Sakya, Kagyu and Mongolian Vajrayana; Navayana. Each has a **Use** button that sets the app to model its practice.
- **Pages**: Today, Traditions, Month, Year & holy days (with .ics and .csv downloads), Moon days (the uposatha in five reckonings side by side), Compare (the same feast across all calendars), How it works.
- **Names** in each tradition's script: Sinhala, Thai, Lao, Khmer, Burmese, Chinese, Korean, Japanese, Tibetan, Devanagari. Spellings not checked against a reference are marked †. Each holy day opens a short note.
- **Design** after early Indian Buddhist art: the Sanchi gateway, the stupa railing, the Wheel of the Teaching, lotus roundels; the title in Brahmi.

See `HOW_IT_WORKS.md` for the rules and `docs/VALIDATION.md` for the checks.

## Put it online (GitHub + Streamlit Community Cloud)

1. On github.com, create a new **public** repository named `sky-uposatha`.
2. Choose **Add file → Upload files** and drag in *everything in this folder*. Upload the `assets`, `data`, `docs`, `ephem`, `sharedcore`, `tests` and `tools` folders as folders.
3. Browsers often skip the hidden `.streamlit` folder. If it is missing after the upload, choose **Add file → Create new file**, type the name `.streamlit/config.toml`, and paste the *contents* of `config.toml for GitHub (paste).txt`.
4. At https://share.streamlit.io choose **Create app**, select the repository, branch `main` and file `app.py`. Under **Advanced settings** pick **Python 3.12**, and set the app's address to `sky-uposatha` (the launcher opens https://sky-uposatha.streamlit.app/), then **Deploy**.
5. The first start downloads the NASA JPL file (32.7 MB) if `ephem/de440s.bsp` was not uploaded.

## Run it on a computer

```
pip install -r requirements.txt
streamlit run app.py
```

## License

MIT License, copyright (c) 2026 Gerad Smith. See [LICENSE](LICENSE). Third-party data, code and fonts keep their own licences: see [THIRD_PARTY.md](THIRD_PARTY.md).
