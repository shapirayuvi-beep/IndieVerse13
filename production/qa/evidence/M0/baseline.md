# M0 Baseline

> **Date**: 2026-12-23
> **PC**: Intel Core 5 120U, Intel integrated graphics (driver 32.0.101.7077), 16 GB, Windows 11, plugged in
> **Game**: High quality, 1600x900 window, vsync off, one copy running, window in front
> **Tool**: `cd game && py -3.13 tools/perf_baseline.py <out.json> [planets|quality|places|split]`; raw data in `perf/`

## Verdict
The game runs, and every scripted test ended with exit 0 and no traceback. Sound was off and nobody played by hand, so audio and
the feel of the controls are NOT ASSESSED. The Windows build was not run (it belongs to M10).

## Frame rate (two rounds each)

| Scene | High, FPS | Meshes in view | Triangles in view |
|---|---|---|---|
| Hearth | 52 / 49 | 35 | 194,000 |
| Lumen | 51 / 52 | 36 | 201,000 |
| Bazaar | 50 / 48 | 54 | 311,000 |
| Ironpeak | 50 / 50 | 41 | 155,000 |
| Hollowmoon | 53 / 57 | 29 | 97,000 |
| Bloomfall | 49 / 48 | 47 | 215,000 |
| Kettle | 48 / 48 | 39 | 257,000 |
| Tessera | 45 / 45 | 53 | 277,000 |
| Skyhop | 49 / 48 | 35 | 211,000 |
| Space | 49 / 50 | 57 | 231,000 |
| Horror hall | 41 / 40 | 320 | 206,000 |
| Horror city | 48 / 47 | 238 | 138,000 |
| Open World hall | 50 / 45 | 233 | 168,000 |
| Open World city | 47 / 49 | 175 | 121,000 |
| Star Shop | 55 / 56 | 41 | 56,000 |

| Quality | Hearth | Space | Open World city |
|---|---|---|---|
| Low | 60 / 62 | 42 / 48 | 58 / 56 |
| Medium | 49 / 50 | 45 / 49 | 53 / 49 |
| High | 50 / 50 | 49 / 50 | 47 / 49 |

Ultra was not measured. "In view" counts visible meshes inside the camera's view and leaves out the shadow pass; it is not a GPU
draw-call counter. Treat a change under about 10% as noise (one space scene differed by 14% between rounds).

## Where the frame time goes (median ms)

| Scene | Whole frame | Drawing only | Drawing in a 320x180 window |
|---|---|---|---|
| Hearth | 21.9 | 17.8 | 5.4 |
| Horror hall | 23.6 | 22.8 | 5.5 |

Most of the time is spent filling pixels, not on Python or on the number of meshes. So M2 has room for smoother meshes, but little room
for a heavier per-pixel shader. A render-scale setting would be the strongest speed option.

## Start-up, memory, freezes

| Item | Value |
|---|---|
| Start-up | 7.5 to 8.0 s on repeat runs, 9.5 to 19.7 s in earlier runs |
| Memory after start (private) | 779 MB |
| Memory after two halls with their cities and the shop | 1,190 MB |
| Freeze when entering a hall for the first time | Horror 2.0 s, Open World 1.8 s, Shop 1.1 s |

## Problems found

| # | Problem | Evidence | Proposed milestone |
|---|---|---|---|
| 1 | Floating sign text on the planets is close to unreadable: its dark shadow covers the letters. Already so in the 22 December audit | `tour/60_lm_hollowmoon.png` | M2 |
| 2 | Low and Medium give no gain in space, so the automatic quality step-down cannot help there | table above | M2 |
| 3 | The game freezes 1 to 2 s when a hall opens | table above | M7, or earlier if the owner asks |
| 4 | The Horror hall is so dark that shapes are lost, and it is the slowest scene | `tour/92_horror_foyer.png` | M7 |
| 5 | The landmark on Hollowmoon is a black shape on its lit side view | `tour/60_lm_hollowmoon.png` | M3 |
| 6 | Small text (key hints, card details, journal) is hard to read at 1280x720 | `gallery_ui.jpg` | M8 |

The brief's own audit holds: facets on terrain, rocks and foliage, box buildings, and landmarks that do not read from orbit
(`gallery_orbit.jpg`).

## Screenshot sets

| Folder | What |
|---|---|
| `gallery_*.jpg` | Overview sheets: landmarks, orbit, interiors and cities, UI |
| `tour/` | Full tour: 328 shots |
| `views/`, `terrain/` | Village to landmark, sky, mountains, caves, orbit: all nine planets |
| `flight/` | Flight, landing, edge of the system, space, Kettle's film |
| `ui/` | Pause, settings, journal, help |
| `simple/` | `COZY_SIMPLE=1` on all nine planets |

`tour/70_home_door.png` and `boot/title/00a_title_early.png` are blank: they were taken behind a fade.

## Changes to test code
- `game/cozy/autotest.py`: the test clock no longer jumps when a hall is being built. Before this, 33 shots were taken behind the fade.
- `game/tools/perf_baseline.py`: new. No gameplay code was changed.
- Earlier, unstable measurements were discarded: Windows appears to slow a window that is not in front, so the tool now asks it not to.
