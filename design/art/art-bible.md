# Art Bible: IndieVerse

> **Status**: Direction v2, approved by the owner on 2026-12-23 (M1 gate)
> **Owned By**: art-director
> **Last Updated**: 23 December 2026
> **Art Director Sign-Off (AD-ART-BIBLE)**: Reviewed twice by the `art-director` agent on 2026-12-23: CONCERNS, then CONCERNS with five text fixes and no third review needed once they were in. All five applied as written. Technical review by `technical-artist`: CONCERNS, seven must-fix items applied. **Owner approval: 2026-12-23**
> **Facts read from**: ROADMAP.md ("Art direction (December 21, 2026)"), game/cozy/data.py (PLANETS), landmarks.py (PLAN),
> world.py (SKY_BODIES, SEA, SEA_COL, RINGS, DECOR, TREE_COLS, SUN_COL), look.py (WORLD_FS, WATER_FS), post.py (LOOKS),
> ships.py (FACTORY, TRAILS), ui.py (GOLD), screenshots game/dist/art-before-after.jpg and art-new-views.jpg.
> **Rule for this document**: the code is the source of truth for facts. When the code and this bible disagree on a
> fact (a hex value, a landmark), the code wins and this bible is corrected. When they disagree on a *direction*
> (how something should look), the bible wins and a task is opened.

Companion documents: `design/product/vision.md`, `design/art/planets/<id>.md` (one sheet per planet), `design/assets/specs/`
(landmark specs), `production/milestones/milestone-plan.md`, `production/qa/evidence/M0/baseline.md` (measured numbers).

**Section 21 is Direction v2 and wins over sections 1 to 20 wherever they disagree.** In sections 1 to 20, "M1" to "M6" in brackets
mean the milestones of the earlier visual pass of 21 December, which is finished. They are not the M0 to M10 of the current plan.

Pillars referenced below (proposed; `design/product/vision.md` holds the idea behind them): **P1** Every world is a place you recognise. **P2** Warmth
first. **P3** Walk out and something is there. **P4** Small worlds, hand-made.

Originality rule that overrides every section: everything is original to IndieVerse. No character, ship, planet, music,
name, UI element or recognisable design is taken from any other game, and no other game is named in our documents or
used as a visual reference sheet.

---

## 1. Visual Identity Statement

**The rule:** *Nine small hand-made worlds lit like a warm painting: every view must say which world you are on at a
glance, and must hold one thing worth walking to.*

When any visual argument cannot be settled, ask: does this make the planet more recognisable, and does it give the eye a
destination? If neither, cut it.

**Principle A: Read the world from shape and sky, not from labels.** (P1)
- Each planet owns a ground palette, a sky gradient, a sun colour, a neighbour body and a landmark set (all fixed in code).
  No two planets share a neighbour colour, a landmark set or a sun colour.
- *Design test*: when a new prop or effect could go on several planets, choose the version that only fits one of them
  (a striped mesa only on Bazaar, a floating slab ring only on Tessera). Generic props (rock groups, bushes) must take the
  planet's own colours (world.py already passes `ground[2]` to rocks and `ground[1]` to bushes and reeds).

**Principle B: Light is painted, warm in the light and cool in the shade.** (P2)
- Lit faces read as one soft warm plane, shaded faces as one cool, slightly violet plane, with a thin warm band where the
  light turns (look.py WORLD_FS: painted ramp `smoothstep(-0.05, 0.42, ndl)`, shade multiplier `(0.86, 0.92, 1.14)`,
  terminator band 0.16). Colour grades stay calm: saturation 0.94 to 1.0 on planets (post.py `planet_*`).
- *Design test*: when a surface looks flat or plastic, fix it by strengthening the light/shade split or the local colour
  variation, never by raising saturation or adding a texture.

**Principle C: Big shape, then quiet story, then everyday props.** (P3, P4)
- Three layers on every planet: 2 to 3 landmarks with strong silhouettes (seen from the village), 1 to 3 small story spots
  a short walk out (old camp, crashed old probe, weathered signpost), then decor.
- *Design test*: when a new object is proposed, decide which layer it belongs to first. A story spot must be small
  (size 1 in PLAN) and must not compete with a landmark's silhouette. A landmark must break the horizon from the village.

---

## 2. Mood & Atmosphere

Each state must look different from the others at a glance. Grade values are from post.py LOOKS
(exposure, saturation, contrast, vignette | bloom).

| State | Emotion target | Lighting character | Descriptors | Energy | Element that carries the mood |
|---|---|---|---|---|---|
| Title / menus | Welcome, anticipation | Painted title art, gold bar, thin gold lines, emblem; warm on deep blue | inviting, ceremonial, calm | Low | The gold bar and emblem (ui.py GOLD `#fac461`) |
| Hearth village (home) | Safe, glad to be back | Golden sun `SUN_COL (1.55, 1.34, 1.06)`, soft blue to peach sky, campfire and village lamp `#ffb36b`; grade sat 1.0, con 1.07, vig 0.26 | warm, lived-in, gentle | Low | The campfire glow against cool evening shade |
| Genre planet, day (exploring) | Curiosity, "what is over that hill" | Planet's own sun colour, clear air, long soft shadows; calm grade (sat 0.94 to 1.0) | open, bright, readable | Medium | A landmark silhouette on the horizon |
| Planet at dusk / night | Wonder, a little hush | Sun turns `(1.0, 0.58, 0.36)` near the horizon, terminator band glows; at night stars show, neighbour body sharpens, lamps and glow plants carry the scene | quiet, magical, deep | Low | The neighbour world, sharp and large in the dark sky |
| Space flight | Freedom, scale | Sun at the origin, painted space sky, atmosphere rims; space grade sat 1.02, con 1.06, vig 0.30, bloom 0.55, filmic mix 0.55 | vast, composed, glittering | Medium to high (boost) | Planet atmosphere rims and rings lit against the nebula |
| Take-off / landing | A small event | Dust puff and a small camera jolt (already in game), landing light on the ground | punchy, brief | High, short | Dust ring under the ship and the landing light pool |
| Interiors: cabin, shop, stage | Cosy, intimate | Warm practicals; cabin grade exp 1.02, sat 1.06, vig 0.36, bloom 0.60, AO 0.80 | snug, glowing, tidy | Low | Lamps with bloom, AO in corners |
| Hollowmoon and the horror hall | Pleasant unease, never disgust | Pale green moonlight `SUN_COL (0.92, 1.12, 1.02)`, thick fog 0.035, high night ambient 1.25 so it stays readable; horror grade exp 1.14, sat 0.9, vig 0.44 | foggy, eerie, still | Low, tense | One green lamp on the leaning tower |
| Puzzle spaces (Tessera, observatory) | Focus, cleverness | Cool crystal light `(1.24, 1.46, 1.6)`; puzzle grade bloom 0.95, sat 1.06 | precise, cool, luminous | Medium | Glowing seams in the slab ring |

Rule: the horror world is the only planet with a green key light and fog above 0.012. No other planet may borrow either.

---

## 3. Shape Language

**Player and characters.** On foot the player is first person (camera on the body's head node), so the player's own
silhouette is the ship. People in cities (citylife.person: cloak, ghost, knight, robot, jelly, critter, cat, deer) are
about 1.6 m tall, rounded and chunky. Each kind has one trait readable at thumbnail size: the cloak's pointed hood and
lantern, the knight's metal helm, the ghost's drape, the robot's box head.

**Environment geometry.**
- Planets are spheres with gentle relief (terrain amplitude `amp` 0.042 Tessera to 0.112 Ironpeak). Round planet curvature
  is the signature: the horizon curves visibly and is close. Never flatten it away.
- Landmarks are verticals that break that close horizon. Geometry follows the world's genre:
  - Rounded and soft: Hearth (giant old tree), Bloomfall (blossom tree, flowered arch), Kettle (windmill, giant mushrooms,
    stacked stones), Skyhop (hoodoo pillars with grass caps).
  - Stepped and banded: Bazaar (striped mesas).
  - Jagged and leaning: Ironpeak (rock spire cluster, arch), Hollowmoon (dead tree, leaning tower, leaning stones lean 0.15).
  - Faceted and rectilinear: Lumen (crystal spires), Tessera (floating slab ring, cubes, monoliths).
  - Facets are allowed only on crystals and on Tessera's cut slabs and cubes. "Jagged" on Ironpeak and Hollowmoon means a jagged
    *outline* with soft edges, never visible triangles (21.2).
- All built shapes carry slight irregularity (Builder `jit` 0.03 to 0.06, wobbling drums, random lean) so nothing looks
  machine-perfect. Exception: Tessera slabs and cubes, which are deliberately clean.

**Hero versus supporting shapes.**
- Hero (largest, highest contrast, may glow): the landmarks (size 8 to 20 in PLAN), the ship, the hall building of each
  world, the neighbour body in the sky.
- Supporting (smaller, lower contrast, planet colours): decor props, grass tufts, flowers, rock groups.
- Story spots sit in between: small (size 1) but with one bright accent (the probe's red dish light, the camp lantern).

**UI shape grammar.** Rounded rectangles and pills, thin gold frames (2 to 5 px), a small gold diamond as the ornament,
soft glows. No sharp-cornered panels, no heavy bevels.

*Design test*: if a supporting prop is taller than half the nearest landmark or brighter than it, shrink or darken it.

---

## 4. Color System

### 4.1 Game-wide palette (meaning, not only colour)

| Colour | Hex | Meaning in this world | Where |
|---|---|---|---|
| Hearth gold | `#e8b44e` | Home, reward, the player's own things | Hearth accent, points |
| UI gold | `#fac461` | The interface voice: titles, points, selected | ui.py GOLD (0.98, 0.8, 0.38) |
| Village lamp amber | `#ffb36b` | People, safety, "come here" | The point light in every village |
| Shade violet (a tint, not a paint) | multiplier `(0.86, 0.92, 1.14)` | Shade, distance, calm | Ambient in shade (WORLD_FS) |
| Discovery cyan | `#8ee4e0` | Something to find, alien glow | Lumen accent, glow crystals, bulb plants |
| Space indigo | `#2e2666` (Lumen zenith, closest code value) | Depth, the unknown | Space backdrop and night skies |
| Ember red | `#c4503e` | Accent only: brick, banners, warning lights | Bazaar accent; ship port light |

### 4.2 Semantic rules

- **Warm = people and safety.** Village lamps, windows, campfires, lanterns are always warm (amber to gold), on every
  planet, including Hollowmoon's village (its tower lamp is green; its village lamp stays amber).
- **Cool glow = mystery and discovery.** Crystals, bulb plants, Starlights, slab seams glow cyan, mint or pale gold.
- **Gold = the player's reward and the UI.** No world prop may use pure UI gold `#fac461` as a large surface (it would
  read as UI). Planet accents near gold (Hearth `#e8b44e`, Kettle `#f4d48c`, Skyhop `#f6cc6e`) are fine on small things.
- **Red is rare.** Red appears only as a small accent: ship port light, probe dish light `(1.0, 0.35, 0.25)`, banners,
  Bazaar brick. Never a large red glow on a planet.

### 4.3 Temperature rules per area

- Each planet's sun has its own temperature (world.py SUN_COL). Warm worlds: Hearth, Bazaar, Ironpeak, Kettle, Bloomfall
  (rosy). Cool worlds: Lumen (violet), Tessera (crystal blue), Hollowmoon (pale green). Neutral bright: Skyhop.
- Shade is always cooler than light on every planet, including cool worlds (shade multiplier applies everywhere).
- Interiors are warmer than the planet outside them.
- Space is cool with warm accents (galactic core, sun glow, atmosphere terminator band `(1.0, 0.56, 0.34)`).

### 4.4 Planet palettes (from data.py PLANETS; sun, sea and motes from world.py)

Ground = (low, high, rock, accent); sky = (zenith, horizon). Sun is SUN_COL normalised to its brightest channel, given as a
hex for reference only (the shader uses the raw values, which are brighter than 1.0).

| Planet | Ground low | Ground high | Rock | Accent | Sky zenith | Sky horizon | Atmosphere | Sun (normalised) | Sea | Motes |
|---|---|---|---|---|---|---|---|---|---|---|
| Hearth | `#4b6a3c` | `#93a862` | `#7c6a58` | `#e8b44e` | `#5683c0` | `#f2c28e` | `#a6c6ec` | `#ffdcae` | `#1f618c` | `#ffd973` |
| Lumen | `#3a376a` | `#6c62b2` | `#2e2a4c` | `#8ee4e0` | `#2e2666` | `#c49ad6` | `#b6a8f2` | `#d0c9ff` | none | `#99f2ff` |
| Bazaar | `#bf935c` | `#e2c288` | `#9a6e4a` | `#c4503e` | `#c98a58` | `#fbe0b0` | `#f6cf98` | `#ffc686` | none | `#ffdb9e` |
| Ironpeak | `#7e3a2e` | `#b26446` | `#4a302c` | `#e89a5e` | `#5e2632` | `#e89a6a` | `#f0987a` | `#ffac80` | none | `#ff9e66` |
| Hollowmoon | `#26352c` | `#4a6250` | `#363640` | `#c8eca4` | `#121e1c` | `#3c5c50` | `#86bf96` | `#d1ffe8` | none | `#b2ff80` |
| Bloomfall | `#5a8644` | `#a2bc6c` | `#8c7c6c` | `#e69cc2` | `#74a6d6` | `#fbd4de` | `#f6b8d6` | `#ffc6cd` | `#38739e` | `#ffb2e6` |
| Kettle | `#8a5c34` | `#c8924e` | `#6e5040` | `#f4d48c` | `#c07a54` | `#f8d8a8` | `#f4b47a` | `#ffcb95` | `#406673` | `#ffcc66` |
| Tessera | `#285e66` | `#4ea29c` | `#2c4a52` | `#eee0a6` | `#1e5560` | `#bde4d8` | `#8ee0d4` | `#c6e9ff` | `#1a8080` | `#fff2a6` |
| Skyhop | `#46784a` | `#8cba6c` | `#706e7a` | `#f6cc6e` | `#4a80d0` | `#d4e6f8` | `#acccf2` | `#fffcf2` | `#246bb8` | `#ffffd9` |

Fog density (data.py `fog`): Hearth 0.010, Lumen 0.012, Bazaar 0.009, Ironpeak 0.011, Hollowmoon 0.035, Bloomfall 0.008,
Kettle 0.012, Tessera 0.010, Skyhop 0.008.

### 4.5 UI palette and how it diverges

The UI uses gold `#fac461` on deep translucent violet-black plates (label card `(0.08, 0.05, 0.12, 0.32)`), cream text
`(0.97, 0.94, 0.88)`, and each planet's accent as a small glow. The UI deliberately does **not** take the planet's ground
colours, so it reads the same on all nine worlds.

### 4.6 Colourblind safety

| Pair that can fail | Where | Backup cue |
|---|---|---|
| Red / green | Ship navigation lights (blinking red, green, white) | Fixed sides (left/right) and the white strobe; never the only signal for anything |
| Green / yellow | Hollowmoon green lamp vs warm village lamp | Different shapes: the green lamp sits on top of the leaning tower; the village lamp is at the campfire; both are named on the map |
| Blue / purple | Lumen and Tessera glow vs Starlights in space | Starlights have their own motion and pickup sound; the minimap names targets |
| Planet colours on the minimap | Nine coloured dots | Every planet is named on the minimap and the big map; never identify a planet by colour alone |
| Gold reward vs amber lamp | Points text vs lamps | Points live only in the HUD (screen space); lamps only in the world |

---

## 5. Character Design Direction

- **Player.** First person on foot; the player's identity in third person is their ship (see Spaceship appearance).
  No player body model is required for the visual pass. If one is added later, it follows the city people rules below.
- **City people.** Chunky, rounded, about 1.6 m, four skin tones (citylife.py), smooth shading (`k.smooth = True`), a
  single accent colour per person and small glowing details (eyes of the cloak figure, lanterns). Friendly, never
  grotesque, including the horror city (ghosts are drapes with two warm eye dots, not monsters).
- **Telling people apart at a glance.** By kind silhouette first (hood, helm, drape, box head, animal), by accent colour
  second. Shopkeepers and quest givers stand at a fixed spot near a light; passers-by move.
- **Pose and expression.** Simple upright poses, slow idle motion, greeting by a floating line (chatter.py). No faces with
  detailed expressions; eyes as dots or glows.
- **Detail at camera distance.** At 10 m a person must read as kind + accent colour. Detail smaller than 0.05 m (buttons,
  stitching) is not modelled.
- **Animals and critters** (cat, deer, critter, jelly) are rounder and smaller than people and never glow except jelly.

---

## 6. Environment Design Language

- **Architecture and culture.** Two layers of history on every planet: today's village (campfire, cabin, kiosks, stalls,
  hall building) and an older, gone civilisation of stone (stone circles, ruined towers, slab ring, arches) whose
  builders are never shown. Story spots (camp, probe, signpost) are traces of earlier travellers like the player.
- **(until section 22 replaces it for a place)** **Texture philosophy: painted vertex colour, no image textures on world meshes.** Colour lives in vertices and blends
  between them: height bands, slope rock, soft patches 15 to 40 units wide, darker hollows. No random colour per triangle and no
  accent-coloured triangles on the ground (both are in geo.planet_mesh today and go in the rendering milestone) and in the shader
  (`grain` variation, slope rock, cavity darkening, fine relief). Why: it suits the small-world painted look, costs no
  texture memory, and keeps every planet editable in code (P4). Image textures are only for UI, the space sky, ring bands
  (1024 x 4 generated), glow sprites and covers.
- **Prop density by area.**
  - Village (inside `flat_r` 0.44 rad of the pad): no decor (world.py skips it); only village buildings, grass tufts and
    motes. Keep the walk paths open.
  - Near ring (0.44 to about 0.8 rad): landmarks and story spots, decor at full density.
  - Far side: decor continues; M2 adds distant mountain ranges as horizon silhouettes.
  - Around the hall building: a clear plot of 12 / R rad (world.py).
  - Under water: nothing.
- **Environmental storytelling without text.** A cold fire ring and a tent tell "someone camped here"; a tilted dish with
  a still-blinking light tells "something fell here"; a signpost with three arms points to places. Each story spot has
  one warm or bright accent so it is found at dusk. M3 adds caves and rock overhangs as further story spots.

---

## 7. UI/HUD Visual Direction

**Art view.**
- **Screen-space HUD**, kept in the four corners: planet name and line top-left, points and supporter tier top-right
  (gold), minimap top-right below points, key hints bottom-left, music strip bottom-right. Soft dark plates sit behind
  corner text so it reads over bright skies.
- **Diegetic touches**: genre signs and labels in the world (billboard text with a dark card), hall names on buildings.
- **Typography**: Comfortaa (Bold for titles and buttons, Regular for body), rounded and friendly. Hierarchy: title >
  points (scale 0.05) > toast (0.042) > subtitles (0.036) > small labels (0.026 to 0.03).
- **Icons**: simple filled shapes (star, diamond, circle with ring) in gold with a soft glow.
- **Animation feel**: short fades and small scale pops, hover and click sounds on every button (done in cycle 5).
- **Style**: the title's gold-bar language (gold bar, thin double frame, diamond) on all panels.

**Built in M8 (24 December 2026).**
- *Plate* (`Skin.plate`): deep violet, thin double gold frame. Every side card, tip card and map card uses it.
- *Panel*: as tall as its content, title, gold rule with a diamond under it, then the content. Nothing crosses the rule.
  The page's own colour is a soft glow from the top left corner.
- *Keys* (`KeyHints`): always drawn as keycaps on a soft dark band, never as "[E]" in running text on the screen.
- *Messages* go under the corner names, or above an open panel. Names on maps sit on dark plates.
- Corner text and hints follow the 0.03 floor. Small game cards and the map's travel buttons are still under it.

**UX view (separate block, from the UX lens).**
- *Readability conflict*: bottom-left key hints in the 21 Dec screenshots are very small and low contrast over bright
  ground (Bloomfall). Recommended floor: no HUD text below scale 0.03 (about 11 px at 720p). Art direction prefers small
  hints to keep views clean; accessibility prefers the floor. Trade-off left to the owner; the floor is the recommendation.
- In-world labels can overlap landmarks and the sky body (seen on Bloomfall and Kettle). Labels must not cover the
  landmark that the view is composed around.
- Nothing may rely on colour alone (see 4.6). Light shafts and bloom must never flash.

---

## 8. Asset Standards

**Art side.**
- **Formats**: PNG (8-bit RGBA) for UI, title art, glow sprites and anything with alpha; JPG (quality 90+) only for large
  opaque backdrops (the space sky). WAV/OGG are audio's domain.
- **Naming** for new files: `[category]_[name]_[variant]_[size].[ext]`, e.g. `env_foam_soft_512.png`,
  `vfx_engineglow_core_256.png`, `ui_btn_primary_hover.png`. Existing files (for example assets/sky/space.jpg) keep their
  names; renaming them is a code change and is not part of the visual pass.
- **Texture tiers**: 256 (sprites, small glows), 512 (UI pieces, foam masks), 1024 (panels, ring bands), 2048 (maximum for
  any new texture, either side). The existing space sky (4096 x 2048) is the only texture over 2048 and stays an exception.
- **(until section 22 replaces it for a place)** **Meshes** are built in code (geo.Builder, kit.Kit). No imported model files for world art. Shapes use low segment counts:
  see the shape table in 21.5, which replaces the older 4 to 10 sided rule.
- **LOD**: none per object today; distance is handled by fog and by keeping props small. M2's far mountains are
  silhouette-only meshes (no detail they cannot show at distance).

**Technical view (separate block, from the technical-art lens).** The owner's rule is that no scene gets slower
than the M0 baseline. The numbers below come from the owner's earlier budget and ROADMAP.md (headless software GL, relative only);
section 19 has the numbers measured on the owner's PC.
- Decor: under about **600,000 triangles across all nine planets** (sum of `world.decor_tris`).
- Landmarks: **merged meshes per planet**: one matte, one metal, one glow (section 19).
- Textures: **no new texture over 2048 px** on either side.
- Draw calls: 560 to 630 separate meshes in space today. Each milestone may add at most two merged meshes per planet
  and must state its count.
- Shadow map 2048 (4096 on Ultra). Water and sky are full-screen-ish shaders: any added cost there must be measured.
- Trade-off to note: merging decor into one mesh per planet cuts draw calls but makes the whole planet's decor draw even
  when most of it is behind the planet. That is accepted (planets are small; the far side is often in view from space).

---

## 9. Reference Direction

No games are used as references. Five non-game sources, each for one specific thing:

1. **Gouache and plein-air landscape painting.** *Take*: two-plane light (one warm lit plane, one cool shade plane, a thin
   warm edge between), and haze that warms toward the sun. *Avoid*: brush-stroke textures and paper grain; we paint with
   light, not with surface marks.
2. **Mid-century national-park travel posters.** *Take*: a limited palette per place and layered silhouettes (near ground,
   landmark, sky body) that name the place without words. *Avoid*: flat poster colour on everything, lettering, and any
   specific real poster's composition.
3. **Museum dioramas and tabletop miniatures.** *Take*: the small-world scale, slightly oversized landmarks, a close curved
   horizon and tidy clusters of props. *Avoid*: visible plastic shine and toy proportions on people.
4. **Real geology: badlands hoodoos, layered sandstone buttes, standing stone circles, sea arches.** *Take*: believable
   strata, weathering and how rock sits on slopes (M1 strata, M3 overhangs). *Avoid*: copying a specific real landmark's
   shape or a famous site's exact layout.
5. **Early space-probe hardware and field instruments in photographs.** *Take*: practical details (dish, struts, panels,
   rivets, cable, landing light) that make the ship and the crashed probe feel used and real. *Avoid*: military or weapon
   forms, insignia, and any recognisable real spacecraft silhouette.

---

## 10. Lighting Philosophy

The light tells the time, the place and where to go. (P1, P2)

- **One sun, a different colour on every world** (world.py SUN_COL):
  Hearth `(1.55, 1.34, 1.06)` golden; Lumen `(1.32, 1.28, 1.62)` violet; Bazaar `(1.75, 1.36, 0.92)` deep gold;
  Ironpeak `(1.72, 1.16, 0.86)` ember; Hollowmoon `(0.92, 1.12, 1.02)` pale green moonlight; Bloomfall `(1.62, 1.26, 1.3)`
  rosy; Kettle `(1.68, 1.34, 0.98)` honey; Tessera `(1.24, 1.46, 1.6)` crystal blue; Skyhop `(1.52, 1.5, 1.44)` clean white.
- **Painted ramp, not a plastic gradient**: lit plane, shade plane, soft edge, thin warm terminator band (WORLD_FS).
- **Sunrise and sunset turn the sun warm** `(1.0, 0.58, 0.36)`; the sky's sun side warms at the horizon.
- **Ambient is a hemisphere**: sky colour from above (zenith x 0.36 + horizon x 0.12 + 0.05), ground bounce from below
  (ground high x 0.28 + 0.05). Shade leans cool.
- **Rim light** in the planet's atmosphere colour x 0.55, stronger by day.
- **Practicals**: up to six point lamps per scene (village lamp `#ffb36b` x 1.6 at the campfire, ship engine and landing
  lights). A lamp must be placed where a player would expect a light (fire, window, lantern).
- **Night stays readable**: night ambient 0.42 on most worlds; Hollowmoon 1.25 because it is a night world by design.
- **Shadows**: soft, nine taps, slope bias, moved in whole texels so they do not crawl. Shadows must be visible on the
  village ground at midday on every planet.
- **Haze**: fog glows toward the sun. Fog is a planet's identity tool (Hollowmoon) and a depth tool elsewhere; it must not
  grey out landmarks at village distance on clear worlds.
- *Design test*: when a view is too dark (Ironpeak and Kettle dusk views on 21 Dec read near-black on the landmarks), raise
  ambient or add a warm rim, do not raise exposure globally.

## 11. Material Philosophy

Few materials, each with a clear job. Everything is vertex colour through one world shader with switches.

| Material | How | Rule |
|---|---|---|
| Painted matte (default) | gloss 0.22, `grain` variation | Most things. Never shiny. |
| Planet ground (`terrain`) | rock on slopes (smoothstep 0.22 to 0.5 slope), cavity darkening, fine relief fading 25 to 90 units | Ground must show rock on steep slopes; M1 adds altitude bands and strata |
| Metal (`metal`) | reflects sky above and ground below, Fresnel edge, tinted highlights | Ship hulls, probe, signs' fittings; never on stone or wood |
| Glass (planned, M5) | sky reflection with Fresnel, faint tint, highlight | Cockpit and portholes only |
| Glow (unlit) | pure colour, picked up by bloom | Lamps, crystals, seams, eyes, ship lights; small areas only |
| Water | four wave trains, sky reflection, sun highlight and glints (WATER_FS) | M4 adds shoreline foam and stronger sky reflection |
| Rings, atmosphere | own shaders, additive or alpha | Space only |

Rules: no photo textures. **(until section 22 replaces it for a place)** No normal maps, no PBR texture sets. Wood is warm brown `(0.42, 0.3, 0.2)` range; stone takes
the planet's rock colour mixed toward grey `(0.55 to 0.6)`.

## 12. Space Environment

Space is composed, not random. (P1)
- **Backdrop**: one painted space sky (assets/sky/space.jpg, made by tools/make_space_sky.py): a warm galactic core with
  dust lanes on the milky band, a glowing nebula shell, a far ringed gas giant with two moons, one large spiral galaxy and
  four small ones.
- **The sun** at the origin with a soft glow; all nine planets orbit within a few hundred units of it.
- **Planets from space** read by the landmark on top and by a soft glow of air in the world's own colour (data.py `atmo`).
  The glow is thickest at the ground and thins to nothing (cozy/space.py), never a glass ball with a hard edge, so the
  landmark stands clear of it. A warm band where day turns to night, and light shining through when the sun is behind (M6).
- **Rings** on three worlds only (world.py RINGS): Bloomfall pink `#ffc7e0`, Tessera mint `#9efaeb`, Ironpeak amber
  `#ffb880`. Two layers (bright banded ring, faint wide dust ring), one clean gap, lit by the sun, darkened in the planet's
  shadow, glowing when seen toward the sun. No other planet gets rings. They lie round the planet's waist as seen with its
  landmark on top, leaning about 31 degrees sideways, so they never cross the landmark (M6).
- **Arrival**: the autopilot comes in low, in front of the pad, with the landmark upright ahead. The name over the pad is
  hidden while flying, and the big name in space fades out as the landmark takes over (M6).
- **Rock belt**: lit by the sun in warm greys; by day the haze of a world hides it.
- **Galaxy map**: every world is a picture of itself, drawn from the game's own models as a small ball with its landmark on
  top (tools/render_worlds.py, run again after any landmark changes).
- **Small discoveries**: 12 Starlights in open space (discover.py).
- *Design test*: a space screenshot must show at least one planet rim and the backdrop without the backdrop competing
  (backdrop stays darker and less saturated than any planet).

## 13. Skies

Each planet's sky is its fingerprint. (P1)
- **Gradient**: three stops (horizon band, planet colour, deeper zenith x 0.78), plus a light band at the horizon and
  warmth on the sun's side (SKY_FS).
- **Clouds**: painted, drifting on a dome; lit by the sun and cool in shadow. Planets with cloud meshes in orbit as well
  (16 clusters): Hearth, Bloomfall, Kettle, Skyhop, Lumen (Lumen's are lilac `(0.86, 0.82, 1.0)`).
- **Neighbour body and moon** fixed above each village (world.py SKY_BODIES): azimuth and elevation in degrees, apparent
  size, two band colours, optional ring. Elevations are 10 to 32 degrees for the big body, so it sits in view when the
  player looks slightly up from the village. Seen through the air by day, sharp at night, faded at the horizon.
- **Sun disc** with a tight core and a soft halo.
- **Night**: stars from the space sky show through as the day fades.
- Rules: no two planets share a neighbour body colour; ringed neighbours only on Lumen, Bloomfall and Tessera; the
  neighbour must never sit behind the main landmark from the village pad (it would merge into one silhouette). Two bodies move for
  this in M7: Skyhop's to bearing 130 (today it is hidden behind the hall) and Kettle's to bearing 285.

## 14. Architecture

- **Villages**: a pad for the ship, a campfire with the village lamp, the cabin on Hearth, kiosks and stalls, and the genre
  hall at its own plot. Buildings are small, chunky, with warm-lit windows and readable roofs.
- **Genre halls** (data.py HALLS): The Abandoned House (horror), The Duel Hall (PvP), The Explorer's Lodge (open world),
  The Kettle Tea House (cozy), The Clockwork Observatory (puzzle), The Sky Gym (platformer), The Star Shop (shop).
  Each hall's exterior is its planet's signature landmark (21.3). It uses the planet's accent colour.
- **Old stonework** (landmarks.py): stone circles, ruined towers with broken crowns and fallen blocks, the slab ring,
  arches. Always weathered, never complete.
- Rules: proportions slightly oversized (doors, windows) for the small-world feel; one warm light per building; no
  modern glass towers; no military structures (Ironpeak's swords and banners are sport and ceremony, not war); no religious symbols on any world (graves
  carry rounded stones, never crosses).

## 15. Vegetation

- Every world has its own plant set (world.py DECOR, counts placed x 1.45); see the planet sheets.
- **Never one repeated blob**: trees are several clumps on a bent trunk, pines are tiered, bushes and rock groups vary in
  size (scale 0.7 to 1.35 x the kind's scale) and turn.
- **Colour comes from the planet**: tree colours from TREE_COLS (Hearth `(0.22, 0.42, 0.26)`, Kettle autumn
  `(0.95, 0.55, 0.22)`, Bloomfall `(0.55, 0.78, 0.35)`, Skyhop `(0.36, 0.7, 0.36)`), bushes from ground high x 0.75
  (Bloomfall mauve `(0.72, 0.55, 0.66)`), reeds from ground high x 0.85.
- **Grass and flowers**: 1,300 tufts and flowers on the four green worlds (Hearth, Bloomfall, Kettle, Skyhop); one in three
  is a flower in the accent, cream, gold or lilac.
- **Glowing alien plants**: bulb plants on Lumen (cyan), Hollowmoon (lime), Tessera (pale gold), plus glow crystals.
- **Motion**: decor sways in the wind (shader, `swayAmt` 1.0); landmarks never sway (`swayAmt` 0.0).
- Rule: vegetation never grows on landmarks' feet in a way that hides their base, and never inside the village area.

## 16. Spaceship Appearance

- Nine original designs (ships.py DESIGNS): Copper Acorn (starter), Night Manta, Comet Needle, Paper Lantern, Star Whale,
  Moon Saucer, Bumble Hopper, Prism Shard, Tea Clipper; eight paint jobs and six engine trails.
- **Character**: practical, well-travelled exploration craft. Every design carries the explorer kit: bent antenna with a
  small dish, side lamps, landing light; the starter also has a strapped cargo pack, a row of rivets on its brass ring and
  a boarding ladder.
- **Never military**: no guns, missiles, armour plates, insignia or aggressive angular forms.
- **Materials**: hull uses the metal material (sky reflection, Fresnel); trim in warm metal; glass in pale cyan to warm
  amber per design.
- **Lights**: blinking red, green and white navigation lights, engine glow that follows the throttle, side lamps, landing
  light pool on the ground. The engine flame is two cones (outer and inner) in the trail colours (Campfire flame
  `(1.0, 0.62, 0.25)` / `(1.0, 0.92, 0.6)` by default).
- **Planned (M5)**: a brighter, cleaner engine glow (hot core, soft outer halo, a small glow on the nozzle rim, scaled with
  throttle) and real cockpit glass (sky reflection with a Fresnel edge, a faint tint, a moving highlight, dark interior
  readable through it at close range).
- Silhouette test: each design must be recognisable as a black shape at 64 px wide.

## 17. Environmental Effects

| Effect | Where | Rule |
|---|---|---|
| Motes (fireflies, pollen, dust, embers) | 95 around every village, planet colour (see 4.4) | Small, soft, slow; never cover the HUD or faces |
| Drifting clouds | Sky dome on all planets with air; cloud meshes on five planets | Painted, lit by the sun |
| Fog / haze | Every planet, density from data.py | Glows toward the sun; heavy only on Hollowmoon |
| Glow bits | Lumen and Tessera (40), Hollowmoon (40), Bazaar (20) | Unlit, picked up by bloom |
| Floaters | Skyhop platforms, Tessera cubes (26 each) | Float 4 to 14 units above ground |
| Water | Hearth, Bloomfall, Skyhop, Tessera, Kettle (world.py SEA) | M4: foam along shores, stronger sky reflection |
| Light shafts | High and Ultra quality | Only from the sun, soft |
| Take-off and landing dust | Every pad, also under the autopilot | A ring of 34 specks (28 for a hand landing) that rolls out over the pad, cream `(0.95, 0.88, 0.75)` on every planet today; a planet-tinted puff is a later option, not in M1 to M6 |
| Entry streaks | Just under the top of a world's air | Short soft streaks in the world's `atmo` colour past the hull, only while moving fast |
| Space dust | Open space, while flying | Tiny still specks that show speed; never dense enough to hide planets |
| Atmosphere glow | Every planet from space | Soft falloff from the ground in `atmo` colour, warm terminator |
| Rings | Bloomfall, Tessera, Ironpeak | Lit, shadowed, forward-glow |

Rule: effects add life at the edges of attention; none may sit between the village pad and the main landmark.

**Built in M9 (24 December 2026).**
- *Nothing flashes.* No white screens, strobes or random flicker. Flames and lamps use `ripple(t)` in `flight.py`, a slow, soft unrest.
- *Travel* goes through a dark veil in the target world's colour (`Game.fade`).
- *Nothing snaps.* Turns, landings and camera changes are eased. Boarding and stepping out glide.
- *Wind* only moves leaves, flowers and grass; feet stay fixed (`ROOTED` in `models.py`). Trunks and walls stand still.
- *Water* has bent wave fronts and calms with distance, so no grid shows.
- *Panels* leave in 0.16 s, messages in 0.35 s.

## 18. Camera Composition

- **On foot**: first person at head height (about 1.7 units above ground, as the screenshot runs place it). Pitch is
  limited to -30 to +60 degrees in the scripted views.
- **From the village pad**: the first landmark (PLAN, about 0.4 to 0.46 rad out) must break the horizon in a level look;
  the neighbour body (10 to 32 degrees up) must be in frame with a 20 to 30 degree upward look.
- **Horizon**: in a level look the curved horizon sits near the lower third; sky fills the upper two thirds. Ground must
  never fill more than half the frame in a level look from the pad.
- **Ship**: chase camera behind and above; the ship never covers the screen centre when thrusting. Turntable shots for
  QA at 6.5 units distance, 2.2 up (COZY_SHIPSHOT).
- **Space**: compose with a planet rim on one side and open nebula on the other; never centre a planet dead-on in the
  standard space shots.
- **Silhouette layering**: near ground, then landmark, then far mountains (M2), then sky body. Each layer is lighter and
  cooler than the one in front.

## 19. Performance Constraints

Measured on the owner's PC (Intel integrated graphics, High, 1600x900): `production/qa/evidence/M0/baseline.md`.

| Item | Limit | How it is measured |
|---|---|---|
| **Frame rate, every scene** | **not below the M0 baseline** (45 to 57 FPS on planets and in space, about 40 in the horror hall); a drop over 10% fails | `tools/perf_baseline.py`, two rounds, alone, plugged in |
| **Decor triangles, all nine planets** | **under about 600,000** | sum of `world.decor_tris` |
| **New textures** | **none over 2048 px** on either side | file check under assets/ |
| Signature landmark (proposed) | under 30,000 triangles. On Bazaar this covers the dome and its four shop fronts; on Lumen the crown, arena and monolith | count printed at build |
| Landmark meshes per planet (proposed) | one matte, one metal, one glow; Bloomfall adds its pond | mesh count |
| Other landmarks per planet (proposed) | under 12,000 triangles together; smooth meshes share vertices | the `landmarks <id> ... triangles N` line |
| Start-up (proposed) | at most +2 s over 7.5 to 8 s for all milestones together | timed repeat run |
| Memory after start (proposed) | at most +80 MB over 779 MB | process private memory |
| Shader | no new texture lookups in loops; any new per-pixel work must be paid for by removing other per-pixel work | perf run before and after |
| Low quality | every look must still be right with the finishing pass off and with `COZY_SIMPLE=1` | screenshot runs |

These landmark limits are ceilings, not goals. They are confirmed or lowered after M3 is measured on Hollowmoon, Bazaar and in space.

**What the baseline says for art**: most of the frame is spent on pixels, not on mesh count. Spend on silhouette and smooth
geometry; be careful with full-screen effects, large see-through surfaces (petals, fog cards, wide glows) and heavier materials.

## 20. Visual Quality Standards (QA checklist from screenshots)

Run: `python main.py --autotest` from game/ with `COZY_VIEWS=1`, `COZY_GROUND_ONLY=1`, `COZY_SPACE_ONLY=1`,
`COZY_SHIPSHOT=1` (one at a time; shots go to `$COZY_SHOTS`, default /tmp/shots). Tick each item per planet where it applies.

**Identity**
- [ ] With the HUD cropped out, the planet can be named from the view (`v_<id>_0`).
- [ ] The ground colours match the planet's low/high palette (no foreign hue covering more than a fifth of the ground).
- [ ] The neighbour body is visible in `v_<id>_sky`, with its ring on Lumen, Bloomfall and Tessera only.

**Light**
- [ ] Lit faces are warm and shade faces cool in `g_<id>_a` and `g_<id>_b`.
- [ ] Shadows are visible on the ground near the village in daylight views.
- [ ] No landmark reads as pure black: its darkest large face still shows its colour.
- [ ] No large area is blown out to white or flat pale (check Bloomfall's meadow).

**Shape and composition**
- [ ] At least one landmark breaks the horizon in `v_<id>_0` and `v_<id>_1`.
- [ ] No in-world label covers the landmark or the sky body the view is about.
- [ ] Decor does not hide a landmark's base.
- [ ] (M1) Slopes show altitude colour bands and layered rock strata; flat ground does not.
- [ ] (M2) Distant ranges show on the horizon as lighter, cooler silhouettes behind the landmarks.
- [ ] (M3) At least one cave or overhang is visible from its approach path, with a dark interior and one accent light.
- [ ] (M4) Shorelines show a thin foam line; the water reflects the sky colour.

**Space and ship**
- [ ] `s1` to `s3`: rings show a clean gap and the planet's shadow; the backdrop is darker than the planets.
- [ ] `ship_back`, `ship_side`, `ship_front`: antenna, dish, lamps, landing light are readable; no part clips.
- [ ] (M5) Engine glow has a hot core and soft halo and grows with thrust (`g_ship_thrust`); cockpit glass shows a sky
      reflection and an edge highlight.

**HUD and readability**
- [ ] Corner HUD text has its plate and is readable on the brightest planet (Skyhop, Bloomfall).
- [ ] Nothing flashes; bloom does not turn the sky milky.

**Originality**
- [ ] Nothing in the frame resembles another game's character, ship, planet, logo or UI.

---

## 21. Direction v2: the team's sketches and the quality bar (locked for approval 23 December 2026)

> Inputs: the team's sketches (19 Dec 2026), the concept paintings, the 22 Dec audit, the M0 screenshots and the owner's brief.
> Sketches decide the idea, this section decides the shape, concepts show the mood.

### 21.1 What makes the game look cheap today

| Problem | Where it shows (M0 evidence) | Cause |
|---|---|---|
| Visible triangles on ground, rock and foliage | every planet, `gallery_orbit.jpg` | one normal and one random colour per triangle |
| Pale triangles scattered on the ground | Lumen, Hollowmoon, `terrain/t_hollowmoon_orbit.png` | accent flecks on 3% of flat faces |
| Box buildings with flat walls | Bazaar, Bloomfall, `gallery_landmarks.jpg` | plain prisms, no trim, bevel or overhang |
| Cone trees all alike | Bloomfall, Hearth | one recipe |
| Landmarks do not name the planet from space | `gallery_orbit.jpg` | roofs and walls seen from above; no tall outline |
| Large faces blown out to white or flat yellow | Lumen crystals, Bazaar mesa, Skyhop pillars, `views/` | pale albedo under a sun brighter than 1.0 |
| Large faces close to black | Hollowmoon house, Bloomfall trunk, `views/v_bloomfall_0.png` | dark albedo with no rim or practical light |
| Even, showroom light indoors | Star Shop, Kettle | uniform ambient |

### 21.2 The quality bar

1. **Soft, sculpted shapes, never raw facets.** Facets only on crystals and Tessera's cut slabs and cubes.
2. **Three levels in every hero silhouette**: one big shape, secondary breaks (cracks, bands, roots, petals), small accents.
3. **Layered depth**: something near, the landmark, the curved horizon, then sky.
4. **Materials read at a glance** (21.6).
5. **One dominant hue per planet and one accent.** Warm light, cool shade.
6. **The landmark names the planet from orbit** as a plain black shape (`design/art/planets/silhouettes.png`).
7. **Values stay in range**: on a lit view no large surface (over 5% of the frame) is above 90% or below 6% screen brightness. Sky,
   sun, glows and open doorways are exempt.
8. **Quiet ground.** At least a third of a village view is calm ground or sky. Remove a prop before adding one.

### 21.3 Signature landmarks

One per planet. On the six genre worlds and Bazaar it is also the door to the hall, which opens the same hall as today.

| Planet | Signature landmark | Black-shape cue | Source |
|---|---|---|---|
| Hollowmoon | Half-buried stone skull; the open mouth is the door; tombstone "1865 / ENTER" on its crown | round skull with cheekbones and a broad slab on top | sketch |
| Ironpeak | Giant sword driven into a cracked boulder; the door is a cleft under the blade | flame-edged sword with a horned guard | sketch |
| Bloomfall | Building-sized pink lotus on a pond, the flowered stone archway rising from its heart is the door | stone arch in a cup of broad petals | sketch |
| Lumen | Game Match arena in front of a crown of crystal spires; the catalog monolith beside it | fan of sharp spires | sketch, concept |
| Bazaar | Star Shop dome with a gold star | dome with a star | concept |
| Hearth | The giant old tree, past the campfire | one wide leaning crown | today's landmark, concept |
| Kettle | The Tea House as a giant teapot with steam | pot, spout and handle | today's hall |
| Tessera | Clockwork Observatory dome with a tilted brass ring and a turning puzzle cube above it | cube on its corner over a ringed dome | today's hall |
| Skyhop | A stepped tower of grass-topped platforms | tall uneven staircase | today's hall |

**Decisions that settle conflicts between the sources**

| Question | Decision | Why |
|---|---|---|
| Hollowmoon: is the door the tombstone or the mouth? | The mouth. The tombstone keeps its "1865 / ENTER" text and glows faintly above it | The owner's brief says to enter through the mouth, and the player arrives on foot |
| The five-point star in the horror sketches | Kept as a carved star: a solid five-point star, one point up, in a plain ring, with no crossing lines | Keeps the team's idea without looking like a real occult or religious symbol in a store for all ages |
| Crosses in the horror concept's graveyard, and on the shop concept's dome | Not used. Graves are rounded slabs; the dome has a gold star | Section 14 |
| Blue banners in the PvP concept | Cream and dark wine banners with a gold sword mark | Blue breaks Ironpeak's one-hue rule |
| Ringed planet in the PvP and shop concept skies | Not used. The sky bodies in section 13 stay | Neighbour rings belong to Lumen, Bloomfall and Tessera |
| The rest of the horror planet sketch | Bats take the O's place on the "HORROR WORLD" sign; the grinning furry creature peeks from behind a grave, small and friendly; the ring on top is not used | Keeps the team's humour without crowding the skull |
| Coins and a flag outside the Sky Gym; a cube of 27 blocks on Tessera | Kites, wind bells and a wind vane; a cube of unequal interlocking slabs | Too close to a famous game and a famous toy |
| "Nature world" sign from the gate sketch | One sign only, "OPEN WORLD" | Two names for one world would confuse |
| Seven worlds in the galaxy concept | All nine worlds stay | The concept is a mood picture |

### 21.4 Scale and placement

Facts from the code: the hall stands 14 to 16 m from the landing pad; the kiosks are 7 to 9 m from the pad, and two of them stand 8.5 to
10.4 m from the hall on the front sides; the player walks on the terrain height, not on meshes. Bearings are degrees in the village's
own compass (`world._frame_at`); every hall is at 214 today.

- **Height**: 0.6 to 1.0 times the planet radius for the tall ones (sword, spires, tree, stepped tower); 0.4 to 0.65 for the wide ones
  (skull, lotus, dome, teapot, observatory without its cube). A wide one is about 0.6 times the radius across or more.
- **Level ground**: today hills reach into the plot, up to 8 m high behind Hollowmoon's hall. The terrain function gets a second level
  area at each signature landmark: level to 12 m, blended out by 16 m. The mesh and walking use the same function. Done in M2, before
  any landmark is built. Level ground still curves down 2 to 3 m over 12 m, so every wide shape follows the curve.
- **Clear plot**: no props, grass or other landmarks within 12 m of the plot centre.
- **Footprint**: within 12 m of the centre at the back and sides. Within 45 degrees of the path, solid parts stop at 7 m (Bloomfall
  8.5 m, Bazaar 7.1 m) and stay 1.5 m from any kiosk. Nothing ever stands on the pad.
- **Exceptions**: Lumen's arena and crown and Hearth's tree are not doors and have their own places, given in the specs.
- **Path**: the door is 2.4 m wide and 3 m high or more, faces the pad, and nothing taller than 1 m stands in the 4 m wide path to it.
  Every doorway has a solid dark wall behind it, because the player can pass through meshes.
- **Ground**: floors, bridges and stepping stones on the path lie flush with the terrain height.
- **From the pad** the door and the lower third are in a level look; the top is seen by looking up. **From orbit** the top breaks the
  planet's outline from at least two of three sides.
- Only the signature landmark may be this big. Every other landmark stays under two thirds of its height.
- **Automatic landing** glides 12 to 18 m above the ground, so its path must rise over the taller landmarks (M3, visual only).

### 21.5 Shape language: what "smooth" means

| Shape | Rule |
|---|---|
| Ground | shared smooth normals, colours blended between vertices, no accent triangles |
| Rock, boulders, cliffs | smooth normals over a lumpy form, with 3 to 6 deliberate creases or cracks; no even ball shapes |
| Trunks, columns, towers | 12 or more sides within 25 m of a path, 8 elsewhere; smooth around, crisp at the ends |
| Foliage | clumps with normals bent outward from the crown's centre, so a crown shades as one soft mass |
| Petals, cloth, banners | curved in two directions, visible thickness at the edge |
| Buildings | bevel or trim on every outer edge over 1 m; stone base; roof overhang of 0.3 m or more; framed windows |
| Crystals, Tessera slabs and cubes | flat faces and crisp edges, with a lighter edge line |

Trees: at least three recipes per wooded planet, no two neighbours alike, each crown at least three clumps.

### 21.6 Materials

| Material | Light response | Colour | Never |
|---|---|---|---|
| Stone | matte, broad soft light | lighter worn edges, darker cracks and base, moss on top faces where the planet is green | shine |
| Metal | sky reflection, tight highlight, bright edge | tinted highlight; dark in recesses | on stone or wood |
| Wood | matte, slight highlight along the grain | lighter and darker bands along the length | even flat brown |
| Crystal | inner glow brighter toward the tip, sharp highlight | saturated body, pale edge line; never plain white | blown-out white |
| Foliage and petals | soft, painted lighter at the thin edges | darker inside the crown, lighter on top | sharp highlights |
| Cloth | matte, soft folds | one colour and one trim | patterns smaller than 0.1 m |

These are vertex colours and switches in the one world shader, not image textures (section 6).

### 21.7 Light

- Each signature landmark has **one key idea of light**: green eyes, forge-gold cleft, gold lotus heart, cyan spires, lit star,
  campfire glow on the great roots, steam-lit lid, slab seams, sun on the top step.
- The door is always the warmest or brightest spot in its view. It must be findable at night.
- At least two village sides are lit well enough to show the landmark's own colour; the dark side gets the planet's rim light.
- Interiors: 30 to 40% of the floor in pools of warm light, the rest darker. No room lit evenly.
- Bloom only on small sources. Glowing surfaces cover under 3% of a normal view.

### 21.8 Text in the world

- Carved or painted words are short: "1865 / ENTER", "HORROR WORLD", "PVP WORLD / ENTER", "OPEN WORLD", "CATALOG".
- Letters are at least 0.6 m high on a landmark and readable from the pad. Words are part of the object. Where a sign is carved, the floating hall name is removed.
- Floating labels must have readable letters: the letter is the brightest part and its shadow stays behind it (today it covers the
  letter, baseline problem 1).

### 21.9 How each milestone uses this

| Milestone | Builds from |
|---|---|
| M2 | 21.5 to 21.7 for ground, rock and foliage; level ground (21.4); shape kit gains smooth lathes, per-vertex colours, crown normals and rounded boxes; 21.8 label fix; section 19 |
| M3 | Hollowmoon, Ironpeak and Bloomfall sheets and specs |
| M4, M5 | Lumen; Bazaar |
| M6 | 21.2 rule 6, `silhouettes.png`, section 12 |
| M7 | Hearth, Kettle, Tessera, Skyhop; interiors by 21.7. Built: `fourworlds.py`, `homestead.py`, `fine.py` (bevels and smooth shapes for all rooms and cities), `interiors.py` |
| M8 | Section 7, 21.8 |

### 21.10 Extra checks on top of section 20

- [ ] The planet can be named from the black shape alone: 64 px tall for the landmark with the planet's edge, 128 px for the whole planet.
- [ ] No triangles visible on ground, rock or foliage at 1280x720 from 3 m.
- [ ] No large surface outside the 6% to 90% brightness range.
- [ ] The door is found within three seconds from the pad, by day and by night.
- [ ] The landmark is recognisable next to its sketch.
- [ ] No cross, pentagram, blood, or other game's design in the frame.

The scripted `COZY_VIEWS` camera stands a few metres from each landmark, so a wall fills the frame. M2 must add three cameras: from the
pad, from the approach path at 25 m, and from orbit on three sides.

---

## 22. Blender art (since stage R1, approved 24 December 2026)
Every place that has been rebuilt in Blender follows this section; where it disagrees with sections 6, 8 and 11, this one wins.
Hearth is the first. A place that has not been rebuilt keeps the older rules, so one place never mixes both on purpose.
Technical side: `docs/architecture/` ADR-0002 and `art/README.md`.

- **Shape first.** The bare grey model must already say what it is. Thickness, joints, a foot that meets the ground, wear where
  hands and weather reach. Nothing is a plain box, ball or cone.
- **Painted, not photographed.** Colour, surface direction and shade are painted by our own materials in `art/lib/studio.py` and
  baked. No photographs, no downloaded images.
- **Materials of Hearth:** cool grey granite (the sun is warm and would turn grey stone brown), brown wood with grain and splits,
  worn paint in red, sea green and cream, dented tin and brass, faded cloth. Moss lies on what faces up.
- **Four shapes** for anything seen more than five times, each turned, scaled and tinted a little differently.
- **The old builders** left weathered stone with brass set into it. Their one mark is a young fern's spiral followed by three
  seeds. It is on the travel gate, which is the same on every world.
- **Names on wood.** Places carry real signs with raised cream letters. Floating names stay only where no sign stands yet.
- **Light things are small:** a lamp's glass, a thin line in the gate. Under three parts in a hundred of the picture.


### 22.1 Inside (since stage R3)
- **A cabin is timber you can read:** posts, beams, plank walls and a plank floor. Nothing hangs in the air: signs, frames and shelves sit on wood.
- **Light comes in pools:** fire and lamps by night, one dusty sunbeam by day. Corners may be dark, the way to every board may not.
- **Everything touches the floor:** what stands on it throws a soft dark shade.
- **Shop furniture is one idea each, told by its outline,** with small wear and one bright part. The shop's picture is made from the same model the player gets.
- **Plaques** are dark wood with cream letters. Joints of the walls keep clear of the boards.
- **Clouds** are banks of soft puffs, lit from the sun's side, never solid balls. Running water is a thin moving sheet that starts and ends on stone or water.
