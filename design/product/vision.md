# IndieVerse — product vision (for the studio)

> Written 23 Dec 2026 from the owners' conversations. The owners are a small team (the founder's sons and friends)
> with their father as sponsor. This file is input for `/start`, `/adopt` and the game brief.

## The idea in one line

An indie-game store you don't browse — you **fly through it**. The whole store is a small, hand-made solar system:
you are a traveller with a little spaceship, every planet is a genre of games, and discovering a new indie game
feels like discovering a place.

## Why

Big stores are endless lists, and small indie games drown in them. IndieVerse turns discovery into a game, so a
player who opens it "just to look" finds games they would never have scrolled to. The store must still be fast for
someone who knows what they want (search, galaxy map, autopilot, catalog) — the world is the fun way in, never the
only way.

## What the player does

- Starts on **Hearth** (home): a cabin they decorate, a profile board, wishlist gallery, trophies, library.
- Flies (or autopilots) between planets. Each **genre planet** has a signature landmark that is also the door into a
  big hall, and through the hall a whole city with people who talk about games, hidden games on shrines, challenges
  and a small genre mini-game.
- **Lumen — Discovery**: the Game Match arena (a game card floats in front of you; swing the sword left = pass,
  right = wishlist), the Hall of Every Game (catalog), Hidden Gems cave, a telescope with picks for your taste, a
  mystery comet.
- **Bazaar — Points Shop**: a star-domed shop town. Players earn points by exploring and playing (never real money in
  the prototype) and spend them on ships, paints, engine trails, cabin furniture, light moods and keepsakes. Shops
  are places you walk into.
- Collect Starlights in space, achievements in the Journal, watch each planet's welcome film.

## The planets (ids from game/cozy/data.py)

| Planet | Role | Signature landmark (target, from the team's sketches) |
|---|---|---|
| Hearth | Home | Giant old tree, stone circle, the cabin |
| Lumen | Discovery | Game Match sword arena + catalog monolith (sketch: catalog kiosk with icon grid and a turning model between < > arrows), crystal spires |
| Bazaar | Points Shop | Domed Star Shop with a gold star + walk-in shop fronts |
| Ironpeak | PvP | A colossal ornate sword thrust into a cracked boulder carved "PVP WORLD / ENTER"; the door is in the rock |
| Hollowmoon | Horror | A giant half-buried stone skull, green-glowing eyes, star rune on the brow; on top a tombstone "1865 / ENTER" |
| Bloomfall | Open World | A building-sized pink lotus on a pond holding a mossy stacked-stone archway with flowers ("OPEN WORLD" / "Nature world" signs) |
| Kettle | Cozy | Windmill, giant mushrooms, tea house |
| Tessera | Puzzle | Floating slab ring, giant cube, clockwork observatory |
| Skyhop | Platformer | Hoodoo pillars, sky gym |

The sketches (design/art/sketches/) are the team's ideas, not the final look: keep the idea recognisable, refine
everything else.

## Features that already exist in the owners' other apps (for later parity, not for the first milestones)

These live on the same computer, next to this project, in `C:\Users\admin\Downloads\CozyRings\CozyRings\`:
- `CozyRings_Discover` (Windows, .NET MAUI) and its `Backend` (ASP.NET Core): Steam account connect (the Steam Web
  API key stays on the server only), recommendations from Steam play history, Game Match, weekly picks.
- `CozyRings_Discover_Mobile` (Android, .NET MAUI): TikTok-style game feed, a six-question Mood Finder where every
  mood has its own world, a weekly Top 3 podium, local sign up / log in, and a Developer Studio (share a game,
  my games, prove ownership with a code on the store page).

The 3D game should grow toward these (e.g. Mood Finder as a place, Top 3 podium on Lumen, developer planet), but only
after the visual transformation is done and approved.

## Hard rules from the owners

- Keep Panda3D and this codebase. Do not replace the game or move engines.
- Original art, names, music and designs only. No assets, characters, ships, logos or recognisable designs from any
  other game. Reference games are for quality and feeling only.
- Premium, not childish: stylised does not mean cartoonish; beautiful does not mean photoreal.
- No purchases, no paid assets or subscriptions.
- No git in this folder (checkpoints are tar archives in `backups/`), unless the owner says otherwise.
- The owner talks in Hebrew. Code, docs and commit-style notes in English; summaries to him in Hebrew.
