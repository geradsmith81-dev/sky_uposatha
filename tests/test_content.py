"""Content checks: every holy day has a note, every preset names real settings."""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import calendars as cv  # noqa: E402
import festivals as fv  # noqa: E402
import sects  # noqa: E402
import theme  # noqa: E402

NO_NOTE = set()


def test_every_feast_has_a_note_and_kind():
    for k, (en, names, kind) in fv.FEASTS.items():
        assert kind in theme.CHIP, k
        if k not in NO_NOTE:
            assert k in fv.EXPLAIN, k
    assert set(fv.EXPLAIN) <= set(fv.FEASTS)


def test_unverified_refer_to_real_names():
    for k, lang in fv.UNVERIFIED:
        assert lang in fv.FEASTS[k][1], (k, lang)


def test_presets_are_valid():
    for s in sects.SECTS:
        for cal, label, p in s["uses"]:
            assert cal == p["calendar"] and cal in cv.ALL
            assert p["school"] in cv.SCHOOLS
            assert p.get("thai_variant", "thai") in cv.THAI_VARIANTS
            assert p.get("tib_version", "phugpa") in cv.TIB_VERSIONS
            assert p.get("tib_school", "all") in cv.TIB_SCHOOLS
            assert p.get("veg", "none") in cv.VEG
            assert p.get("jp_sect", "all") in fv.JP_SECTS


def test_scripts_have_fonts():
    langs = {lang for _, names, _ in fv.FEASTS.values() for lang in names}
    assert langs <= set(theme.SCRIPTS), langs - set(theme.SCRIPTS)
