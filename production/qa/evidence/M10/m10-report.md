# M10 report: performance, Windows build, release check

2026-12-24. Status: finished, waiting for the owner. Backup before the work: `backups/2026-12-24_pre-M10.tar.gz`.

## Play it

- `game/build/win_amd64/IndieVerse.exe`
- To give to someone: `game/dist/IndieVerse-Windows.zip` (89 MB, 176 MB unpacked). Unzip anywhere, open `IndieVerse.exe`. Nothing to install.

## Found and fixed

1. **The built game crashed when it was started from any folder but its own**, for example by a shortcut. One set of pictures was looked for in the wrong place. Fixed.
2. **Start-up had grown** from 8.2 s to 12.6 s since the first version. Now about 8.7 s. All 194 meshes of the galaxy were compared before and after: identical.
3. **Memory kept growing** in a long game: closed cities stayed in memory, up to nine at once (1,733 MB after nine rounds). They are now cleared behind the dark veil of a door, in 1 to 14 ms. Five rounds of halls, cities and the shop stay at 1,171 to 1,179 MB.

## Frame rate, 1600x900, plugged in, Intel integrated graphics

First version (M0) and final version in turn, on the same day. Averages of two rounds. Under 10% is noise.

| High | First version | Final |
|---|---|---|
| Hearth | 46.9 | 47.2 |
| Lumen | 44.0 | 46.0 |
| Bazaar | 45.2 | 45.0 |
| Ironpeak | 51.0 | 47.0 |
| Hollowmoon | 53.5 | 50.6 |
| Bloomfall | 48.4 | 46.2 |
| Kettle | 49.6 | 48.0 |
| Tessera | 44.7 | 42.0 |
| Skyhop | 48.2 | 46.4 |

No world is more than 10% below the first version. Eight percent on Ironpeak is the largest drop; an earlier pair of runs today gave 7% there. So Ironpeak is probably a little slower. Most worlds draw about twice the triangles they did.

Halls and cities, one sample each, before the start-up and memory fixes: Horror hall 41.9 (was 39.1), Horror city 46.2 (47.6), Open World hall 48.9 (49.5), Open World city 47.9 (47.0), Star Shop 52.1 (51.0).
The other halls and cities were not measured.

| Quality, final version | Hearth | Space | Open World city |
|---|---|---|---|
| Low | 74 | 58 | 66 |
| Medium | 52 | 56 | 52 |
| High | 49 | 45 | 48 |
| Ultra | 42 | 41 | not measured |

In the first version Low gave 63 on Hearth and 49 in space. Space on High was measured three times, two rounds each: 14% slower, equal, and 10% slower than the first version, 8% on average.

| Other | First version | Final |
|---|---|---|
| Start-up | 8.2 s | 8.7 s |
| Memory after start | 782 MB | 757 MB |
| Longest freeze at a hall door: Horror, Open World, shop | 2.2, 1.8, 1.3 s | 0.6, 0.4, 1.3 s |

The door freezes are for a hall that was not built ahead during the walk.

## Checks

- Unit tests: landing 6, match 6, shop 5 pass.
- 26 game runs from source and the same 26 with the exe unpacked from the zip into another folder with a space in its name: all exit 0. The numbers of pictures match.
- The exe was also opened the normal way, with sound on: title, Start exploring, the welcome film, clean exit. `built_normal_start.png`.
- The owner's own save file is unchanged.

## Release check

| Item | State |
|---|---|
| Playable Windows build | Yes |
| Crash report for the player | Yes, a message and `crash.txt` |
| No keys or passwords in the game's code and asset folders | None found in a text search |
| Tried on another PC | **No.** Only on this one |
| Someone listened to the sound | **No.** Sound loads without errors |
| Someone played by hand from start to end | **No** |
| Signed exe | **No.** Windows may show an "unknown publisher" warning |
| Program icon | **No.** Windows shows a plain one |
| Licences | Panda3D, Python, NumPy and the font are in `licenses/`. **Texts for FFmpeg, OpenAL and Cg are missing** |
| Rights to the 11 songs | **The owner has to confirm** |
| Sample data | Games, prices and reviews are samples. A new player starts with 2,340 points. Buying takes no payment |

Good for showing to people and for a playtest. Not ready to sell or publish until the bold items are closed.

## Changed files

`cozy/game.py`, `lumen.py`, `organic.py`, `geo.py`; `setup.py`, `README.md`; new `licenses/`, `tools/make_zip.py`; `tools/perf_baseline.py` has new parts `ultra` and `long`.
One tool was installed with the owner's yes: `setuptools` for Python 3.13. It is used only for building.

## Still open from before

- Fixed on 2026-12-24, after this report: Game Match could count one fast swing for two cards on slow frames. The build and zip were made again.
- The pause menu closes at once, without a fade.
