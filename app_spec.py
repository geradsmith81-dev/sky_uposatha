"""Sky Uposatha's settings for sharedcore (the app's identity stays in the app's own modules)."""
from sharedcore.appspec import AppSpec

SPEC = AppSpec(
    app='Sky Uposatha', slug='skyuposatha', prefix='SKYUPOSATHA', port=8515,
    install_folder='SkyUposatha', data_folder='SkyUposatha',
    icon=r'assets\uposatha_icon.ico', shortcut='Sky Uposatha.lnk',
    data_dirs={'SKYUPOSATHA_EPHEM_CACHE': ('cache', 'ephem')},
    clear_title='downloaded copy of the astronomy file',
    clear_text=('Sky Uposatha keeps nothing about you on this computer. The only thing it may store here is a '
                'downloaded copy of the NASA JPL astronomy file (de440s.bsp, about 33 MB), and only if the copy in '
                'the program folder is missing. Deleting it is safe: it is downloaded again when needed.'),
)
