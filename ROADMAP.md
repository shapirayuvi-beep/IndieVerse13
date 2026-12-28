# CozyRings — audit and development roadmap

Written 21 Dec 2026, after round 17 (solar-system edge, planet films, easy travel, painted menu).
Source: /mnt/project-files/cozyrings-galaxy/game (Python 3.13 + Panda3D 1.10, ~15,300 lines in cozy/).
We have the full source, so source-level work is safe. Backups: /mnt/project-files/cozyrings-galaxy/backups/.
No git (the owner's rule). No purchases. All art, characters and music stay original.
Budget: there is no spending meter this session can read, so no dollar figures are reported. Each cycle ends with a
report of what was done and tested, so the owner can decide whether to continue.

## 1. What the game is (architecture)

| Area | Files | What it does |
|---|---|---|
| Boot, modes, input, music, panels | game.py (1,700 lines) | one Game class: modes title / foot / ship / auto / home / stage / intro |
| Galaxy | world.py, models.py, decor.py, kit.py, geo.py | 9 procedural planets, sky, decorations, kiosks |
| Flight | flight.py, nav.py | fixed-step physics, chase camera, edge of system, target lock, autopilot |
| Halls and cities | halls.py, cities.py, citylife.py, citygames.py, facades.py | 6 genre halls, 6 cities with people, activities, genre games |
| Discovery, home, shop | stages.py, home.py, shophall.py, ships.py, store.py | Game Match, cabin, Star Shop, hangar |
| Look | look.py, post.py, boards.py | world shader, shadows, bloom/SSAO/FXAA/tone mapping, painted signs |
| UI | ui.py, titlescreen.py, minimap.py, intro.py | panels, HUD, toasts, painted title, minimap and big map, planet films |
| Tests | autotest.py | scripted headless runs with screenshots (COZY_* switches) |

## 2. Measurements (headless Linux, software GL, so only relative numbers count)

- Start-up: about 10 s before the first frame. 2.1 s of it is one function (world.star_texture); the rest is building meshes shape by shape (geo.Builder.add called about 17,000 times for the galaxy, 82,000 by the time all six cities are built).
- Memory: 425 MB at start, 525 MB in space, about 990 MB after visiting five cities. Halls and cities are never unloaded, so memory only grows.
- Draw calls: 560 to 630 separate meshes in space, 900 to 1,500 with a city loaded. Nothing is merged after building. On a modest Windows GPU this is the most likely cause of low frame rates.
- Per-frame Python work is small (under 2 % of frame time). But the music watcher lists three folders on disk every 0.5 s: 1,300 folder scans in 5 minutes. On Windows with a slow or synced disk this can cause small stutters.
- Post effects (SSAO + bloom + FXAA + tone mapping) run at full window size with no quality setting except F9 on/off.

## 3. Weak spots found, by system

Critical (stability, performance, friction)
1. No settings screen: no graphics quality levels, no fullscreen switch, no mouse sensitivity or invert, no separate sound-effects volume, no FPS display. A player with a weak PC has no way to make it run well except a hidden F9 key.
2. Esc opens a long help text instead of a pause menu. The help is one wall of text (about 400 words).
3. Memory only grows (halls/cities kept forever).
4. Too many separate meshes (draw calls).
5. Music folders scanned on disk twice a second.
6. Slow start-up (10 s) with only "Drawing the galaxy..." text.

Gameplay
7. On foot: no footstep sounds, no head bob or landing feedback; jump/jetpack feel is basic.
8. Ship: new flight model is good; take-off and landing have no camera moment or sound of their own.
9. Progression: points, tiers, quests at the campfire, 24 hidden games, 120 city collectibles, Star Shop. But there is no single place that shows progress (no journal or achievements), so collecting feels aimless.
10. Interaction prompt and toasts use different styles; some toasts carry long instructions.

World and NPCs
11. City people walk and talk, but dialogue is one line with a game tip; no personalities, no reaction to the player (look at you, wave), no idle variety.
12. Planets outside the halls are fairly bare between landmarks; few things to discover between planets in space.

Visuals
13. Space backdrop is a single star texture: no nebula depth, no distant galaxies; planets have no atmosphere glow seen from space, no rings except the logo idea.
14. UI panels (glass and gold pills) don't yet match the new painted title (gold bar, thin lines, emblem).

Audio
15. 16 synthesized sound effects; no ambience per planet, no footsteps, no UI hover sounds outside the title, no landing/take-off sounds.

## 4. Roadmap (order chosen by value: what a Windows player feels first)

Cycle 2 — Critical gameplay and technical (now)
- Pause menu on Esc in the new title style: Resume, Settings, How to play, Planet films, Music, Main menu, Quit.
- Settings screen: graphics quality Low / Medium / High (post effects, SSAO, shadows, bloom, render scale), fullscreen on/off, mouse sensitivity, invert Y, music and effects volume, show FPS. Saved between sessions.
- Automatic safety net: if the game runs under ~25 FPS for several seconds, offer to switch to a lower quality.
- How to play: short sections (On foot, Ship, Places, Keys) instead of one wall of text.
- Fixes: music folder scan cached; old halls/cities unloaded (keep the last one); merge static meshes to cut draw calls.

Cycle 3 — Graphics, environments, lighting
- Atmosphere glow on every planet from space and from the ground at dusk; better water and cloud layers; more ground detail between landmarks; per-planet colour grading pass.

Cycle 4 — Space exploration and ship
- Layered space sky (nebula, distant galaxies, dust), planetary rings on one or two worlds, approach and landing camera moments, take-off dust and sound, small discoveries in space (drifting signals, comets with rewards).

Cycle 5 — UI/UX
- One design language from the new title screen across panels, HUD, toasts, maps, shop and mini-game screens; consistent hover and click sounds.

Cycle 6 — NPCs and world
- People look at you and wave, small idle actions, several lines of dialogue with distinct personalities per city, secrets and hidden corners in each city.

Cycle 7 — Progression
- A Journal: exploration milestones, collectibles per city, hidden games, achievements with rewards (paint, trails, furniture), and clear next goals.

Cycle 8 — Audio
- Footsteps by surface, planet ambiences, landing/take-off sounds, softer and varied UI sounds, music crossfades between areas.

Cycle 9 — Performance
- Faster start-up (cache generated textures, batch mesh building), level of detail for far city blocks, memory checks while moving between all worlds.

Cycle 10 — Full regression and polish
- Run the whole checklist below on the final build.

## 5. Testing checklist (run after each cycle; headless scripted runs, then screenshots reviewed)

- [ ] Title: menu keys and mouse, music and help panels open/close, start and Galaxy map start.
- [ ] Hearth: walk, jump, jetpack, cabin in/out, campfire quests, music panel.
- [ ] Ship: board, take-off, boost, cruise, brake, assist off, land, step out, crash bounce.
- [ ] Navigation: target marker, R lock, gold arrow, J autopilot and cancel, B big map travel, edge of system.
- [ ] Planet films: first landing shows film, Space skips, replay from help and map.
- [ ] Each of 6 halls: enter, mini-game, city gate, city map, a talk, a collectible, the genre game, leave.
- [ ] Lumen Discovery stages, Star Shop purchase and hangar, cabin furniture.
- [ ] Pause menu and every setting (once cycle 2 lands), settings saved after restart.
- [ ] Memory and mesh counts recorded in space and after all cities.
- [ ] Windows build: zip contents (covers 24, fonts 3, music, shop 38, sfx, title 18), exe contains new code.
- Not testable here: real Windows GPU speed, real mouse/keyboard feel, real audio output.

## 6. Progress (21 Dec 2026, all cycles run in one go as the owner asked)

- Cycle 2 done: pause menu (Esc), Settings (quality Low/Medium/High, full screen, mouse sensitivity, invert, music and effects volume, FPS), automatic quality step-down when slow, shorter How to play, music folder scan cached, halls/cities beyond the last two unloaded, 420 firefly meshes merged into 6.
- Cycle 3 done: painted drifting clouds, warmer horizon on the sun's side, softer sun glow in every planet sky.
- Cycle 4 done: painted space sky picture (tools/make_space_sky.py: nebulas, milky band, dust lanes, distant galaxies), rings on Bloomfall, Tessera and Ironpeak, 12 Starlights in open space (cozy/discover.py), dust and a small jolt on take-off and landing.
- Cycle 5 done: hover and click sounds on every panel button, clearer key hints; pause/settings use the title's gold-bar style.
- Cycle 6 done: passers-by greet you with a floating line (per city), talkers have a personal line on later talks and recommend a new game (cozy/chatter.py).
- Cycle 7 done: Journal (L, Esc > Journal) with 17 achievements and points (cozy/journal.py).
- Cycle 8 done: footsteps by floor type, landing thud, ambience loops (wind, night, space, town) crossfading by place (cozy/audio.py, tools/make_sfx.py).
- Cycle 9: space sky loaded from a picture instead of drawn at start-up; memory check across all six cities.
- Cycle 10: full scripted regression and the Windows build.

## 7. Graphics overhaul (21 Dec 2026, the owner's 13-phase visual brief)

Audit findings: flat single sun colour on every planet; shadows only 6 taps with fixed bias (speckles, crawling edges); terrain one flat colour per facet; metal and glass looked like plastic; water had one simple ripple; rings unlit; no light from the ship; one colour grade for all planets; corner text hard to read over bright skies.

Done (all in code, no bought assets; references used only for mood):
- Lighting: sun colour per planet (golden desert, rosy meadows, cool crystal light, pale moonlight...), warm sunrise/sunset light, haze that glows toward the sun, 9-tap soft shadows with slope bias, shadow map moved in whole texels (no crawling), Ultra = 4096 shadow map.
- Materials: metal reflects sky/ground/space with a Fresnel edge and coloured highlights (ship hulls); planet ground gets rock on slopes, darker hollows and fine relief that catches low sun.
- Space: two-layer rings with a clean gap, lit by the sun, darkened in the planet's shadow, glowing when seen toward the sun; warm terminator band and back-light glow in planet atmospheres; painted space sky from before.
- Ships: shiny hull, engine glow that follows the throttle, blinking red/green/white lights, engine light and landing light on nearby ground.
- Water: four wave trains, sky reflection, sharp sun highlight and glints. Vegetation sways in the wind (shader, decor only).
- Post: light shafts from the sun (High/Ultra), a colour grade per planet; Medium drops SSAO and shafts; Low turns the finishing pass off.
- UI: soft plates behind the corner HUD text.
Not changed: gameplay, character designs, city layouts.

## Art direction (December 21, 2026): warm, handcrafted, original

the owner's brief asked for the feel of a handcrafted space-exploration game (Outer Wilds as the feeling to aim for). Nothing is
copied: no assets, models, characters, planets, music, names or UI from that game. These are the rules IndieVerse now follows.

**Principles**
- Every planet is a small, deliberately composed world: a few big landmarks you can recognise from the village, a few quiet
  "story spots" a short walk away (an old camp, a crashed old probe, a weathered signpost), then the everyday props.
- Light is painted, not plastic: lit faces read as one warm plane, shade as one cool, slightly violet plane, with a soft edge
  and a thin warm glow where light turns into shade. Colour grades are calm (saturation about 1.0, not 1.1 to 1.18).
- The sky tells you where you are: each planet has its own neighbour world (some ringed) and a small moon placed above the
  village horizon, seen through the air by day and sharp at night.
- Space is composed, not random: a warm galactic core with dust lanes on the band, a glowing nebula shell, a far ringed gas
  giant with two moons, one big spiral galaxy and four small ones.
- Vegetation differs per world and is never a single repeated blob: bent trees with several clumps, tiered pines, bushes,
  rock groups (a boulder, a leaning stone, pebbles), reeds, glowing alien bulb plants.
- Ships look like practical, well-travelled exploration craft (antenna and dish, cargo pack, rivets, side lamps, landing light,
  ladder) without becoming military.

**Planet palettes and landmarks**
| Planet | Palette (ground, sky) | Landmarks | Neighbour in the sky |
|---|---|---|---|
| Hearth | olive green, warm grey stone, gold; soft blue to peach | giant old tree, stone circle | pale cratered moon |
| Lumen | muted violet, soft cyan; deep indigo to lilac | two crystal spires, ruined tower | ringed violet giant |
| Bazaar | sand, ochre, brick red; amber to cream | two striped mesas, windmill | twin small moons |
| Ironpeak | rust, red rock, ember orange; wine to apricot | rock spire cluster, natural arch, ruined tower | huge amber gas giant on the horizon |
| Hollowmoon | moss green, slate, pale lime; deep green night | giant dead tree, leaning ruined tower with a green lamp, leaning stones | big grey-green moon |
| Bloomfall | meadow green, blossom pink; sky blue to rose | giant blossom tree, flowered arch, small stone circle | pink-white ringed world |
| Kettle | autumn orange, butter yellow; terracotta to cream | windmill, giant mushrooms, stacked stones | big butter-yellow giant |
| Tessera | teal, sea green, pale gold; deep teal to mint | floating ring of stone slabs, stacked stones, crystal spire | ringed turquoise giant |
| Skyhop | fresh green, sky blue, sunny yellow | hoodoo pillars with grassy tops, arch | pale blue world |

**Tools considered**: the game is Panda3D with Python-built geometry and GLSL shaders, so new art is made in code (Python
shape kit, painted textures in numpy/PIL). Blender's Python module (bpy 5.3, official, on PyPI) does work with this Python, but
it was not used: the game builds its worlds in code when it loads, and Blender models would add a few hundred megabytes of
tooling plus a glTF import step to the Windows build for little gain at this art style. No AI 3D or texture generator was available without an account or payment, so none was used.
Nothing was installed or bought.

## Studio round (December 21, 2026, evening)
- Adopted Claude Code Game Studios into this folder (see docs/adoption-plan-2026-12-21.md). Panda3D is outside its engine table, so engine routing is off; no git here, checkpoints are tar files in backups/.
- Art bible, one sheet per planet, milestone plan M1-M6, and an art director review: design/art/, production/milestones/, production/reviews/.
- Built: mountain ranges around every village and a big massif on the far side; rock in level layers in each world's stone colour; pale caps on the highest tops; sand and moving foam at the shore; distance haze on far ground; caves on Hearth, Lumen, Ironpeak, Kettle, Skyhop.
- Next round, from the review: one range shape per world kept out of landmark sightlines, caves that differ per world and are lit inside, Hearth's first frame, shoreline and ship screenshots.
