# ADR-0003: Games added by developers (local trial)

- **Status**: built as a trial; waits for the owner's yes. Date: 2026-12-27
- **Context**: developers should add pictures, a trailer and a link, and players should find the game while walking in the world.

## Decision
1. **No server yet.** The form (`game/assets/form/index.html`) is served by the running game to this computer only (`cozy/devform.py`: 127.0.0.1, random port, secret in the address, Host and Origin checked, CSP). Python's own `http.server`; no new dependency.
2. **Storage** (`cozy/devgames.py`): `~/.cozyrings/games/my-…/` holds `game.json`, a cover, 1-5 pictures and an optional MP4/WebM trailer. Everything is checked when it is saved and again when it is read. The player's `save.json` is not used.
3. **In the world** (`cozy/bigscreens.py`): the three newest added games of a kind stand on big screens in that city, the rest are in its list of games, in the Hall of Every Game and in Game Match. The nearest screen plays its trailer. Screens are put up while playing and leave everything else as it was.
4. **Honest page**: "New" in place of stars, "IndieVerse has not checked this game", no buying and no points. The link opens only on a click and names its site. Only https links.
5. Added games are kept out of `data.GAMES`, so positions, choices and counts of the galaxy's own games do not change.

## Limits of the trial
English text only (the font has no Hebrew, Arabic or emoji); 60 games; pictures 4 MB; trailers 150 MB, 3 minutes, 1920x1080. Nobody else sees the games.

## What a public version needs (owner's decisions)
A server and its cost, developer accounts and proof of ownership, checking before a game appears, reports and removal, terms and privacy text, ages.
