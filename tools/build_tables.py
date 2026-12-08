"""Rebuild the precomputed table from the JPL ephemeris.

  data/sky_events.csv.gz   moon phases, solar terms, sidereal ingresses and lunar-day midpoints, 1850-2150
                           (a few minutes)

Run from the app folder:  python tools/build_tables.py
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sky_engine  # noqa: E402

if __name__ == "__main__":
    t0 = time.time()
    df = sky_engine.build_events()
    print(f"written: {sky_engine.EVENTS_FILE} ({len(df)} events, {time.time() - t0:.0f} s)")
