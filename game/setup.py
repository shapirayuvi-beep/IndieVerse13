"""Build the game:  py -3.13 setup.py build_apps   (makes build/win_amd64/IndieVerse.exe). See README.md."""
from setuptools import setup

# parts of Python the game never uses, left out to keep the folder small
NOT_NEEDED = ['tkinter', '_tkinter', 'IPython', 'requests', 'urllib3', 'charset_normalizer', 'setuptools', 'pkg_resources', 'pip',
              'pytest', 'numpy.f2py', 'numpy.testing', 'numpy.distutils', '_testcapi', '_testinternalcapi', '_testlimitedcapi', '_ssl', '_hashlib', '_bz2']          # no secure connections: the only server is the small form on this computer (devform.py)

setup(
    name='IndieVerse',
    version='0.1.0',
    options={
        'build_apps': {
            'gui_apps': {'IndieVerse': 'main.py'},
            'icons': {'IndieVerse': [f'tools/icon/icon_{n}.png' for n in (256, 128, 48, 32, 16)]},      # made by tools/make_icon.py
            'console_apps': {'IndieVerse-debug': 'main.py'},
            'include_patterns': ['assets/**/*', 'licenses/*'],
            'exclude_patterns': ['tools/*', 'build/*', 'dist/*', *(f'assets/title/{n}.png' for n in ('sky', 'planet', 'station', 'clouds_far', 'clouds_near', 'towers', 'ledge', 'hero', 'scarf', 'lantern', 'vignette', 'emblem')), 'assets/title/shot/*'],      # the title is the starkeeper's table now (assets/title/table)
            'exclude_modules': {'*': NOT_NEEDED},
            'plugins': ['pandagl', 'p3openal_audio', 'p3ffmpeg'],
            'platforms': ['win_amd64'],
            'log_filename': '$USER_APPDATA/IndieVerse/output.log',
            'log_append': False,
        }
    },
)
