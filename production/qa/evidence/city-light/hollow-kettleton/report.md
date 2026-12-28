# Hollow Town and Kettleton: wet streets, lit windows, lamp cones, film colours

2026-12-27, after Yuval's yes to the Prism City pilot. Backup before it: `backups/2026-12-27_pre-city-light-3.tar.gz`. Nothing was taken from the video.

- **Hollow Town:** wet cobbles that mirror windows, lamps and the moon, warm windows, green cones under the lanterns, darker film colours.
- **Kettleton:** the same at evening strength: damp stones with faint reflections, lit windows, weak warm cones, warmer colours.
- **All cities:** lit windows were hidden behind the flat far picture of their wall, so houses looked dark from afar and on Low. Fixed; weak in the two daylight places.

`before_after_*.png`: rows are High before, High after, Low before, Low after (`horror` is Hollow Town, `cozy` is Kettleton).

## Checks

- Everything you can bump into, use, buy or find: the same lists with and without the new lights in both towns; `test_same_city` (six cities) and `test_same_play` pass.
- 19 unit test files pass (two new tests in `test_nightlight.py`).
- Tours of all six cities from source on Low: 26 pictures each, no errors. The first run found that The Wildlands no longer built (a changed function missed one caller); fixed, and its tour and both comparison tests were run again.
- Memory: Hollow Town 2178 to 2186 MB over six rounds, Kettleton 2194 then 2294 to 2301, level from round two.
- Speed on battery, new lights switched on and off within one run, 16 pairs a view, five views, median ratio. High: Hollow Town 3 to 10% slower, Kettleton 3 to 8%. Low: Hollow Town 3 to 16% (slowest view 9.2 ms), three of five views over the 10% goal; Kettleton 1 to 8%.
  Runs in separate processes said up to 40% on High; switching within one run did not show it, so that was drift between runs.

Not checked: speed on the charger, Medium and Ultra. The switch does not cover the new film colours.

## Built program
Tours of both towns in the built program on Low: exit 0, 26 pictures each, no errors, no crash file (`built_program.png`). Zip 299,579,832 bytes (limit 300 MB). The real save was not touched.
