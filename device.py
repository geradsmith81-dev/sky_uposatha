"""Phone layout switch (thin wrapper: the code is in sharedcore/device.py).

It starts ON when the browser says it is a phone and can be changed in the sidebar. With it on, the settings
move into a fold-out panel at the top of the page and the month is shown as a day-by-day list.
"""
from sharedcore.device import KEY, PHONE_WORDS, detected, input_panel, phone, switch  # noqa: F401
