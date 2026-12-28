# The menu: the starkeeper's table (2026-12-26)

Asked for by Yuval, with a description written by another AI (no pictures came with it, and the pictures it linked belong to other sites, so none were used). Everything was modelled and rendered here in Blender.

- `art/title/starkeeper.py` (scene), `game/tools/make_title_table.py` (packing), `game/cozy/starkeeper.py` (screen), `game/assets/title/table` (1.5 MB).
- Six drawers, six things on a brass orrery, each with its own motion; start flies out of the window; any choice ends the opening at once. New setting "Calm menus" (no turning, no parallax, no flight). Pause and settings use the same wood and brass. `titlescreen.TitleScreen` stays as the fallback.

| Check | Result |
|---|---|
| Real window 1600x900, High, first 42 s, a choice every 2 s, while the cabin is built | 57 pictures a second, longest gap 78 ms |
| Same, second run of 14 s | 48 a second, longest gap 86 ms |
| Frame time without waiting for the screen, old menu / new menu | Low 3.5 / 6.7 ms, High 4.5 / 7.4 ms |
| Shapes looked at | 1920x1080, 1280x720, 1280x800, 1024x768, 1720x720; also simple mode, no `COZY_ART`, new save, calm + Low |

Unthrottled hidden runs show stops of up to 0.9 s with the new and 6.6 s with the old menu; they do not appear in a real window.

Still weak: a thing keeps its face to you while the orrery turns (it does not turn with the arm); the arms move in steps of five degrees; at 4:3 the right end of the desk is cut off; the letters of the small engraving are hard to read under 1080p.

Zip 299.46 MB. All unit tests, test_same_play (7) and test_same_city (6) pass; the Windows program ran the whole menu without an error.
