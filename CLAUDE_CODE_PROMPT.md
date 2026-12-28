# Mission brief for Claude Code — IndieVerse: full studio transformation

Read this whole file before you do anything. It is the owner's brief for a long, multi-session job. Work through it
milestone by milestone, using the Claude Code Game Studios agents and skills as the studio that does the work.

---

## 0. Who you are working for and what this is

- **Project**: IndieVerse — an indie-game *store* that is a 3D game. The player is a traveller with a small
  spaceship in a hand-made solar system; every planet is a genre of indie games, with halls, cities and
  mini-games where you discover games. Full vision: `design/product/vision.md`.
- **Codebase**: `game/` — Python 3.13 + Panda3D 1.10.16 + numpy, about 18,000 lines in `game/cozy/`. Everything 3D
  is built procedurally in code (meshes in `geo.py`, `kit.py`, `models.py`, `facades.py`, `landmarks.py`,
  `world.py`, `halls.py`, `cities.py`, `shophall.py`, `home.py`), one main shader in `look.py`, post-processing in
  `post.py`, UI in `ui.py`, `titlescreen.py`, `minimap.py`, `intro.py`. Image assets in `game/assets/`, made by
  scripts in `game/tools/`. Read `ROADMAP.md`, `game/README.md` and `CLAUDE.md` first.
- **Owner**: the project's owner (he speaks Hebrew). His sons and their friends are the team. Write code and docs in English, but
  every summary, question and milestone report *to the owner* must be in **Hebrew**, short and plain.
- `web/` is an older three.js experiment. Ignore it unless a decision needs it.

## 1. Set up the studio (Claude Code Game Studios)

Framework: **https://github.com/Donchitos/Claude-Code-Game-Studios** (MIT). This folder does *not* yet contain the
framework's `.claude/` folder, `project.yaml` or templates — only a `CLAUDE.md` that was written when the project was
first adopted.

1. Clone the framework into a temporary folder **outside** this project
   (`git clone https://github.com/Donchitos/Claude-Code-Game-Studios.git ../ccgs-tmp`).
2. Read its `README.md`, `UPGRADING.md`, `CLAUDE.md`, `.claude/docs/setup-requirements.md` and
   `.claude/docs/directory-structure.md`. Install it *into this project* the way the framework says to for an
   existing project: copy `.claude/` (agents, skills, hooks, rules, docs, templates, engines, statusline),
   `project.yaml`, and the top-level folders it expects (`docs/`, `production/`, `tests/`, `tools/`,
   `references/`, `studio-tests/` if needed). **Never overwrite** this project's `game/`, `design/`, `ROADMAP.md`
   or `web/`.
3. Merge `CLAUDE.md`: keep the framework's `CLAUDE.md` as the base and put this project's notes (the first block
   of the current `CLAUDE.md`: Panda3D, no engine change, art bible, visual test command, no git, backups) at the
   top. Delete `../ccgs-tmp` when done.
4. Tell the owner (in Hebrew) to restart Claude Code in this folder so the hooks and permissions load, then
   continue.
5. Run `/start` and choose **existing work**, then `/adopt` (and `/project-stage-detect` if `/start` suggests it).
   Engine: Panda3D is **not** in the framework's engine table. Set `engine.name` to the closest honest value the
   framework accepts for a custom engine (or leave it unset if that is what the docs say for unsupported engines),
   set `engine.code_root: game/cozy` and the test root to the autotest (see §6), and record the decision in an ADR
   (`/architecture-decision`). Do **not** let any skill scaffold a new web/Godot project or move code.
6. Settings (`/project-settings`): `modes.rigor: standard`, `review_mode: full` for art and UI work (lean is fine
   for pure plumbing), `project.goal`: a free-to-try store/game the team will show to investors and players.
   For `modes.automation`, pick the most hands-off setting the framework offers that still keeps its safety rules
   (read setup-requirements.md). **Owner's standing approval**: you may create and edit files inside this project
   folder for the milestones below without asking each time. You must still stop and ask at every **milestone gate**
   (§5) and before anything destructive, any new dependency, any download, or any spend.
7. Write `production/session-state/active.md` as the framework describes and keep it current, so the work survives
   compaction and new sessions.

If a skill or agent named in this brief does not exist in the version you cloned, use the closest real one and say
so in your report. Do not invent agents.

## 2. Inputs you must study before designing anything

| Input | Where | Use it for |
|---|---|---|
| Art bible (draft, includes §21 "Direction v2") | `design/art/art-bible.md` | Palettes, light, shape language, per-planet identity, QA checklist. §21 is the new target. |
| The team's hand sketches | `design/art/sketches/` | Signature landmarks (horror skull + "1865 ENTER" tombstone, PvP sword in rock, Open World lotus + stone gate, Discovery catalog kiosk, horror planet). **Ideas, not final art**: keep each idea recognisable, refine shape and detail. |
| Concept paintings | `design/art/concepts/` (thumbnails + `all_concepts_sheet.jpg`), full size in `design/art/concepts/full/` if the owner added them | The visual target for the galaxy, Horror, PvP, Open World, Discovery and the Points Shop. Note: the shop concept wrongly shows a cross on the dome — the game uses a **gold star** there. Do not copy AI-painting artefacts or the shop concept's clutter. |
| Audit screenshots (before) | `design/art/audit-2026-12-22/` | What the game looks like today. Every "after" shot is compared with these. |
| Product vision | `design/product/vision.md` | What the store is, the planets, owner rules, later feature parity. |
| The roadmap and earlier audit | `ROADMAP.md` | Known performance and memory problems; what is already done. |

### Quality references (for feeling and quality bar only — never copy anything)

- **Rayman Legends** (and its 2026 re-release): handcrafted, illustrated-looking environments; strong silhouettes;
  layered foreground / middle / background; beautiful colour composition; lively animation; every object looks
  designed by an artist.
- **Kirby and the Forgotten Land**: inviting 3D spaces, soft appealing shapes, rich vegetation, warm sunlight and
  natural shadows, clear composition, a world that is a joy to walk around.
- **Outer Wilds**: small planets that feel like real places with history; atmosphere and skies; sense of scale and
  mystery; landmarks you see from far away; space that feels vast and beautiful.
- **Astro Bot**: the galaxy hub — a map of distinct, themed worlds you fly into, each instantly recognisable from
  space by its shape.

Per the art bible's originality rule, no other game is *named* inside the project's documents; describe the
qualities instead. No character, ship, planet, logo, UI or recognisable design from any other game.

## 3. What the audit already found (start from here, verify it yourself)

The image assets (space sky, title art, planet films, shop renders, covers) are already decent. The "cheap" look
comes from the **procedural 3D**, i.e. from code:

1. **Faceted terrain**: `geo.planet_mesh` uses one face normal and one random colour per triangle at icosphere level
   5. Smooth vertex normals, per-vertex colour (height bands, slope rock, soft large-scale colour drift, painted
   occlusion in valleys) and level 6 on non-simple quality would change every planet at once. Walking uses the
   analytic `Terrain.height`, not the mesh, so mesh changes are safe for movement.
2. **Faceted props**: rocks, bushes and foliage are `blob()` icospheres with flat normals; trees are identical cones.
   `Builder.add` already supports `smooth=True`; `Kit.smooth` exists. Give organic shapes smooth normals, add 3–4 tree
   recipes per planet, vary crowns, add bevels / trims.
3. **Box buildings**: facades and halls are plain prisms — no roof overhang detail, trims, window frames, stone bases,
   wear. Interiors are lit evenly and look like showrooms.
4. **Landmarks too small to read from space**, and they are not the planets' entrances yet.
5. **Space**: good painted sky, but planets need stronger silhouettes and atmosphere from orbit.

Contract to respect when you change buildings: every function in `facades.FACADES` builds in a local frame (x right,
y away from the visitor, z up, front faces −y) and **returns the distance from the origin to its front door**;
`world._hall_door` turns that into the interactable and `game.py` uses `p.hall_door` for leaving halls. Carved text
can be printed on a card with `world._poster(p, M, o, world.text_texture(text, colour), w, h)`. Keep `COZY_SIMPLE=1`
(old GPUs) and the Low/Medium/High/Ultra settings working.

## 4. The mission

Transform IndieVerse into a premium, beautifully art-directed stylised 3D space adventure, in which **the whole store
is the galaxy** (no separate menus-first store UI), built from the team's sketches and the concepts — and keep every
existing feature working. Not only the art: the studio owns design, art, tech, UI/UX, performance and QA.

Target experience:
- **Galaxy hub** that feels like flying between themed little worlds; each planet recognisable from space by its
  signature landmark and silhouette; your ship flies in and lands at the village or the landmark.
- **Signature landmarks are the doors** of their worlds: Hollowmoon skull (enter through the mouth; tombstone
  "1865 / ENTER" on its head), Ironpeak sword in the boulder ("PVP WORLD / ENTER", door in the rock), Bloomfall lotus
  with the flowered stone archway on a pond (bridge or stepping stones to it; "OPEN WORLD" sign).
- **Lumen / Discovery**: the Game Match arena — a floating game card with a glowing arrow on each side; the player
  swings the sword left (pass) or right (wishlist) — plus the catalog monolith (icon-grid screen, turning model
  between < > arrows, from the sketch), Hidden Gems cave, telescope, comet; more discovery mini-games later.
- **Bazaar / Points Shop**: the star-domed shop with walk-in shop fronts around it (hangar for ships, paint workshop,
  furniture boutique, engine-trail stall); inside, distinct places you walk into and buy with points.
- **All nine planets** get the same quality pass, each keeping its identity (art bible §4.4 palettes, §10 light).
- **UI** that belongs to the same world: elegant gold / cream / deep-violet, not a generic sci-fi dashboard.

## 5. Milestones, owners and gates

Plan this with `producer` and `creative-director`: turn it into epics and stories (`/create-epics`,
`/create-stories`), estimates (`/estimate`) and a milestone plan in `production/milestones/`. Use the team pipelines
(`/team-level`, `/team-ui`, `/team-polish`, `/team-qa`) where a feature needs several agents. Suggested order:

| # | Milestone | Lead agents (consult others as needed) | Key skills | Gate: shown to the owner |
|---|---|---|---|---|
| M0 | Adopt + baseline: framework installed, ADR for the engine, the whole game runs, baseline screenshot set and FPS numbers recorded | producer, technical-director, qa-lead | `/adopt`, `/project-stage-detect`, `/architecture-decision`, `/smoke-check`, `/perf-profile` | Baseline gallery + plan, in Hebrew |
| M1 | Art direction v2 locked: art bible updated and signed off; per-planet sheets `design/art/planets/<id>.md`; asset specs for every landmark | creative-director, art-director, technical-artist, world-builder | `/art-bible`, `/asset-audit`, `/asset-spec`, `/design-review` | Art bible + planet sheets; **owner approves the direction before any big build** |
| M2 | Rendering foundation: smooth painted terrain, smooth organic props, material language (stone/metal/wood/crystal/foliage) in the shader, lighting and colour grade per world, LOD/merging so the new detail does not cost FPS | technical-artist, engine-programmer, performance-analyst | `/create-architecture` (if needed), `/dev-story`, `/perf-profile` | Before/after on all 9 planets + FPS table |
| M3 | Signature landmarks as entrances: Hollowmoon, Ironpeak, Bloomfall (from the sketches), readable from space, doors working | world-builder, level-designer, technical-artist, gameplay-programmer | `/team-level`, `/dev-story`, `/story-done` | Shots from space, approach path and door, side by side with the sketch and concept |
| M4 | Discovery planet (Lumen) and the Game Match sword arena + catalog monolith | level-designer, gameplay-programmer, ux-designer, ui-programmer | `/team-level`, `/team-ui`, `/ux-review` | Video-like sequence of screenshots of a full Game Match round |
| M5 | Points Shop planet (Bazaar): shop town with walk-in shops, interiors re-lit | world-builder, level-designer, economy-designer (only to keep prices as they are), technical-artist | `/team-level`, `/dev-story` | Exterior + every shop interior |
| M6 | Galaxy hub and space: planet silhouettes and atmospheres from orbit, approach and landing moments, galaxy map that shows each world by its landmark | technical-artist, gameplay-programmer, ux-designer | `/team-polish`, `/dev-story` | Orbit shots of all planets, flight sequence |
| M7 | Remaining planets (Hearth, Kettle, Tessera, Skyhop) + halls and cities interiors to the same bar; vegetation, buildings, story spots | world-builder, level-designer, technical-artist | `/team-level`, `/team-polish` | Before/after for each |
| M8 | UI/HUD and title: panels, HUD, galaxy map, journal, pause/settings, planet films — one visual language | ux-designer, ui-programmer, art-director, accessibility-specialist | `/team-ui`, `/ux-design`, `/ux-review` | Every screen before/after |
| M9 | Animation and polish: ship, water, clouds, vegetation sway, camera transitions, UI transitions; nothing flashes | technical-artist, gameplay-programmer | `/team-polish` | Short descriptions + shots |
| M10 | Performance, Windows build, release check: frame rate on Low–Ultra, memory, start-up time; `python setup.py build_apps`; the built exe launches and plays | performance-analyst, devops-engineer, qa-lead, release-manager | `/perf-profile`, `/regression-suite`, `/gate-check`, `/release-checklist` | Final report + playable build path |

At every gate: run `/milestone-review` (or the framework's equivalent), show the evidence, and **wait for the owner's
"yes" in chat** before starting the next milestone. If he asks for changes, loop inside the milestone.

Later (only after M10 and only if the owner asks): feature parity with the owners' other apps — Mood Finder as a
place, weekly Top 3 podium, Steam connect through the existing backend (`..\CozyRings_Discover\Backend`; the Steam
key stays server-side), developer planet / studio (share a game, prove ownership). See `design/product/vision.md`.

## 6. How to see the game (mandatory for anything visual)

Never judge a visual change from code. For every visual story: build, run, capture, look, compare, fix, then ask
the art-director agent to review. Keep a before/after gallery in `production/qa/evidence/<milestone>/`.

From `game/` (Windows PowerShell shown; the same env vars work in bash):
- Install: `pip install -r requirements.txt`
- Play: `python main.py`
- Quick scripted tour with screenshots (about 330 PNGs: spawn, space, Lumen, Game Match, catalog, halls, cities,
  shop, cabin, landmarks `60_lm_*`, building fronts `97_front_*`):
  `$env:COZY_QUICK=1; $env:COZY_SKIP_TITLE=1; $env:COZY_SHOTS="..\production\qa\evidence\run"; python main.py --autotest`
- Focused runs (one at a time; see `game/cozy/autotest.py`): `COZY_VIEWS=1` (village → landmark views and sky),
  `COZY_TERRAIN_SHOTS=1` (orbit, mountain horizon, caves), `COZY_GROUND_ONLY=1`, `COZY_SPACE_ONLY=1`,
  `COZY_SHIPSHOT=1`, `COZY_HALLS_ONLY=1`, `COZY_CITY_ONLY=1`, `COZY_SHOP_ONLY=1`, `COZY_TITLE_ONLY=1`,
  `COZY_INTRO_ONLY=<planet>`. You may add new switches to `autotest.py` (e.g. a camera that frames each signature
  landmark from the approach path, the side and from orbit).
- Also test with `COZY_SIMPLE=1` and with the Low graphics setting.
- Look at every screenshot you rely on (open the PNG). Compare with the concept and the audit "before" shot.

## 7. Quality bar (acceptance criteria for every visual story)

- No raw facets on terrain, rocks, foliage or organic shapes (crystals and Tessera's slabs may stay faceted).
- Every scene has one clear focal point, then secondary shapes, then quiet detail, then depth/haze; negative space is
  kept — no clutter.
- Each planet is identifiable with the HUD cropped out; its signature landmark breaks the horizon from the village
  and is readable from orbit.
- Materials read at a glance (stone matte and chipped, metal with a highlight, wood warm, crystal lit from inside,
  plants soft). Warm light, cool shade; controlled saturation; bloom never milky; no flashing.
- Characters stay friendly; the horror world is spooky-fun, never gory.
- Performance: at least the same FPS as baseline on the same machine at High; Low must stay smooth on a modest GPU;
  the game's own auto-lower-quality still works. Report draw calls, triangles, memory and start-up time per milestone.
- Every existing feature still works (walking, flight, autopilot, landing, halls, cities, mini-games, Game Match,
  catalog, shop purchases with points, cabin, journal, music, settings, saves). The autotest must finish with no
  Python tracebacks.

## 8. Rules

- Do not replace the engine, start a new project, or rewrite systems that work. Improve in place.
- Before each milestone, make a checkpoint: `tar` of `game/` (and changed docs) into `backups/` with the date and
  milestone in the name. No git unless the owner says so.
- New dependencies (e.g. a glTF loader, Blender-made models): only free, trusted, open-licence tools, only with an
  ADR and the owner's yes. No purchases, subscriptions or paid assets. No suspicious downloads.
- Original work only; no assets taken from other games or from the internet without a clear free licence (record
  the licence in `assets/LICENSES.md` or the docs).
- Never claim something works or looks better without a screenshot that shows it.
- Keep `production/session-state/active.md` current; after any compaction, read it first.

## 9. Start now

1. Do §1 (setup) and tell the owner in Hebrew when he must restart Claude Code.
2. After the restart: `/start` → existing work → `/adopt`, then M0.
3. End M0 with a short Hebrew report: what the studio found, the milestone plan, and the first decisions you need
   from him (as multiple-choice questions where possible).
