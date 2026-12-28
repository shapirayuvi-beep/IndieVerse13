# IndieVerse: the game

A little solar system where every planet is part of the indie game store. Built with Panda3D (Python).

## Play

Open `build/win_amd64/IndieVerse.exe`, or unzip `dist/IndieVerse-Windows.zip` anywhere and open `IndieVerse.exe` in it.
It shows the finished look by itself; set `COZY_ART=0` before opening it for the old look (from source it is the other way round: set `COZY_ART=1` for the new one).
Keep the exe together with the files around it. Nothing has to be installed. Windows 10 or 11, 64 bit.

- Your progress: `%USERPROFILE%\.cozyrings\save.json`
- If something goes wrong: `%LOCALAPPDATA%\IndieVerse\output.log` and `%APPDATA%\IndieVerse\crash.txt`

## Run from source

`py -3.13 -m pip install -r requirements.txt`, then `py -3.13 main.py`.

## Build the Windows version

    py -3.13 -m pip install setuptools
    py -3.13 setup.py build_apps
    py -3.13 tools/make_zip.py

The first build downloads Panda3D and NumPy from pypi.org into `build/__whl_cache__`. To build again without the internet,
set `PIP_NO_INDEX=1` and point `PIP_FIND_LINKS` at a folder that holds the two wheels.

## Test

- `py -3.13 main.py --autotest` plays the game by itself and saves pictures to `COZY_SHOTS`. The built exe takes the same switch.
- `py -3.13 -m unittest discover -s tests/unit/landing` (also `match` and `shop`), from the folder above.
- `py -3.13 tools/perf_baseline.py out.json planets` measures speed; `long` checks that memory does not keep growing (about 2.5 GB on Low, the same after every round).

Set `USERPROFILE` to a temporary folder first, so a test never touches your own progress.

Code: `cozy/game.py` (walking, ship, autopilot, store panels), `cozy/world.py` (sun, sky, planets, villages), `cozy/geo.py`
(terrain and mesh builder), `cozy/ui.py` (HUD and panels), `cozy/data.py` (planets, sample games, shop items).
Licences of the free parts: `licenses/`.
