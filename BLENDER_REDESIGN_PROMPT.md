# Mission: rebuild every visual in IndieVerse as real art, made in Blender

Read this whole file before doing anything. It is a long, multi-session job. Work through it stage by stage, show real
screenshots, and stop at every gate.

---

## 0. The short version

IndieVerse works well as a game and looks weak as art. Yuval, one of the team, said it plainly: *it all looks like it was
built out of basic bodies: balls, boxes and cones.* He is right, and the cause is structural. Every object in the game is
assembled in Python from primitive shapes, coloured with flat vertex colours and rounded a little at the edges. More
polish on that method will not fix it. The previous art pass (milestones M2 to M10) already tried.

**Your job: replace the look of everything in the game with properly designed, modelled, sculpted, textured and lit 3D art
made in Blender, and keep the game itself working exactly as it does now.**

The quality target is *Outer Wilds*: the same level of craft, atmosphere, believability and cohesion. Section 3 says what
that means in practice. The target is the level, not the content. Do not copy any of its designs.

The test for every single asset: **a stranger looks at a screenshot for two seconds. Do they see a place that an artist
designed, or do they see shapes?** If they see shapes, it is not finished.

---

## 1. Who you work for, and how

- **The owner** leads. He approves direction, new tools, and every gate. Report to him in **Hebrew**, short and plain.
- **Yuval** is his son and asked for this redesign. His complaint above is the reason the job exists. Treat his visual
  feedback as important, and bring anything that needs an owner's decision to the owner.
- Code, docs and file names are in English.
- Read first, in this order: `production/session-state/active.md`, `CLAUDE.md`, `design/product/vision.md`,
  `design/art/art-bible.md`, `design/art/planets/*.md`, then look at every image in `design/art/sketches/` and
  `design/art/concepts/`, and at the newest pictures in `production/qa/evidence/M7`, `M8` and `M10`.
- Use the studio agents where they help: `creative-director` and `art-director` for direction and review,
  `technical-artist` for the pipeline, `world-builder` and `level-designer` for places, `engine-programmer` for loading,
  `performance-analyst` for frame rate, `qa-lead` for checks.

### Decisions the owner must make before the big work starts

This plan overturns rules he already approved. Do not quietly break them. Write ADR-0002 and ask him, in one message:

1. **Blender-made model files** become the source of world art. Today the art bible (section 8) says "No imported model
   files for world art", and the original brief asks for an ADR and the owner's yes.
2. **Image textures on world meshes** become allowed. Today art bible sections 6 and 11 say vertex colour only, no normal maps.
3. **New limits** for triangles, texture memory, start-up time and download size (section 6 below).

Until he says yes, you may do stages R0 and R1 as a separate test, without replacing anything in the real game.

### Rules that never change

- Keep Panda3D and this codebase. No engine change, no new project, no rewrite of systems that work.
- Original work only. No models, textures, characters, ships, logos or recognisable designs from any other game. No
  downloaded asset packs. Everything is made in this project, in Blender, by you.
- No purchases, no paid add-ons, no subscriptions. Ask before any download or any new dependency.
- No other game is named inside the project's design documents (art bible originality rule). Describe the quality instead.
- No git. Save a dated tar in `backups/` before each stage.
- Never touch the owner's real save, `~/.cozyrings/save.json`. Run tests with `USERPROFILE` pointed at a temporary folder.
- Spooky is fine, gore is not. No crosses, pentagrams, or real religious symbols. No military weapons on ships.
- Nothing flashes or strobes.
- Never say something looks better without a screenshot from the real game that shows it.

---

## 2. What is wrong today

Look at the game yourself before you agree with this list.

| Problem | Where you see it |
|---|---|
| **Primitive construction.** You can name the primitive behind each object: ball, box, cone, cylinder | Everywhere. Worst in people, animals, city houses and furniture |
| **Characters are stacked balls and boxes.** No anatomy, no pose, no hands, no clothing | `citylife.py`: `person()` and `animal()` |
| **City houses are boxes with a roof** and square windows stuck on. Streets are one flat plane with a painted line | All six cities in `cities.py` |
| **No surface.** Flat colour plus one noise pattern shared by all. Stone, plaster, cloth and clay look like the same plastic | Everywhere |
| **Uniform bevels.** Every edge has the same roundness, so everything looks like a soft toy | Output of `fine.py` |
| **Rubber rocks.** Smooth lumps with drawn-on cracks. No planes, no strata, no broken edges | Skull, boulder, cliffs, stone circles |
| **Foliage is a solid lump** with a bumpy surface, not leaves | Trees, bushes, grass lips on the platforms |
| **Nothing has history.** Nothing is repaired, stained, chipped, patched, tied, leaning or overgrown | Everywhere |
| **No joins.** Objects sit on or cut through the ground: no foundation, dirt, roots, debris or contact shadow | Buildings, posts, rocks, trees |
| **One level of detail.** Big shape, then nothing. The eye has nowhere to go up close | Teapot, dome, tower, shop fronts |
| **Floating name plates** cover the view | Villages and cities |
| **Pale, washed colour** on bright worlds, crushed blacks on dark ones | Bloomfall, Skyhop, Prism City, Hollow Town |
| **Empty floors and walls** in very large rooms | Kettle Tea House, Clockwork Observatory, Duel Hall |

What already works and should stay: the round little planets with a close curved horizon, a palette for each world, the
painted title screen, the painted space sky, the gold-on-violet interface, the landmark ideas from the team's sketches,
and all gameplay.

---

## 3. The quality target, in words you can act on

These are the qualities to match. They describe craft, and none of them asks you to copy a design.

1. **Believable function.** Everything looks as if someone built it, for a reason, from materials they had. You can see
   how it stands up, how it opens, how it was fixed. A ship has hatches, straps, pipes and a ladder because people use them.
2. **Handmade frontier character.** Wood, canvas, rope, tin, patched metal and warm lamps next to vast, strange nature.
   Homely against cosmic is the emotional core.
3. **Strong simple masses, rich secondary shapes, restrained detail.** The silhouette reads from space. The middle shapes
   tell you what it is. The small detail rewards walking up to it. Detail is clustered, with calm areas around it.
4. **Stylised, not cartoon, not photoreal.** Real proportions of weight and thickness, simplified surfaces, painterly
   texture with visible material. No toy look, no big glossy bevels.
5. **Geology that makes sense.** Rock has layers, fracture planes, fallen blocks and dust that gathers below. Each planet
   has one geological story, and every rock on it belongs to that story.
6. **Atmosphere carries scale.** Haze, coloured air, light shafts, lit dust and deep skies. Small worlds feel huge because
   light and air separate near, middle and far.
7. **Few light sources, strong contrast.** One key light, cool ambient, small warm practical lamps. Darkness is allowed,
   readable, and beautiful.
8. **Muted base colours, precious accents.** Most surfaces are earthy and quiet. Saturated or glowing colour is rare and
   therefore means something.
9. **Traces of life.** A mug on a rail, a jacket on a hook, a chalk drawing, a half-finished repair, a path worn into grass.
   The world tells stories without text.
10. **Mystery.** From every village you can see one thing you want to walk to and do not yet understand.
11. **One hand.** All assets look like one artist made them: same edge language, same texture density, same colour
    discipline, same level of wear.

### Style sheet

| Topic | Rule |
|---|---|
| Edges | Vary the radius by material: cut stone 1 to 3 cm with chips, timber 1 to 2 cm with splits, cast metal 0.5 cm, plaster 3 to 6 cm and lumpy, cloth none. Never one bevel value on a whole object |
| Straight lines | Almost none. Beams sag, posts lean 1 to 4 degrees, roof ridges dip, stones in a course vary in height and tone |
| Repetition | Any element seen more than 5 times has at least 4 variants plus rotation, scale and tint variation |
| Thickness | Everything has it: doors, shutters, leaves of iron, cloth hems, roof edges |
| Joins | Every object that touches another shows how: nails, straps, rope, mortar, roots, dirt, flashing |
| Base contact | Every building and rock has a transition to the ground: foundation course, soil build-up, moss, gravel, grass |
| Texture | Hand-painted feel over real material structure. Broad brush variation, soft edge highlights, painted dirt in recesses. No photos |
| Wear | Follows logic: edges that get touched, water running down, sun bleaching on top, soot above fire, moss on the shaded side |
| Glow | Under 3% of a normal view, and always from an object that would give light |

---

## 4. The pipeline (tested on this PC, 24 December 2026)

**Tools present:** Blender 5.3.1 at `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`, Python 3.13 with
Panda3D 1.10.16 and NumPy 2.2.6 (`py -3.13`). Plain `python` on this PC is 3.8, do not use it. Nothing new must be installed.

**What was tested with one small rock:**

| Route | Result |
|---|---|
| Blender in the background (`blender -b --factory-startup --python script.py`) with modifiers, UV unwrap and a Cycles AO bake | Works |
| `.glb` loaded directly by Panda3D | Loads, but arrives with Y up (rotated) and without its vertex colours |
| `.obj` loaded directly by Panda3D | Loads with vertex colours, also with Y up |
| **Own exporter: Blender mesh to `.npz`, then `.npz` to `.bam`, plus baked PNG** | **Works, right way up, with colour, normals, UVs and texture. Use this one** |

The rock used Panda3D's own simple lighting. It has **not** been tested in the game's own shader or on a real planet: that
is the first task of stage R0. When baking to a file from the background, give an absolute path, relative ones failed.

### Folder layout

```
art/                              Blender sources, never shipped with the game
  lib/          materials.py, shapes.py, wear.py, foliage.py, bake.py, export.py, render.py
  <area>/<asset>.py               one script per asset or asset family: builds it from nothing
  <area>/<asset>.blend            saved result, so the team can open and edit it by hand
  renders/                        turntables and beauty renders for review
game/assets/models/<area>/        <asset>.bam  (levels of detail as separate named nodes)
game/assets/textures/<set>/       <set>_col.png, <set>_nrm.png, <set>_orm.png, <set>_glow.png
game/cozy/assets3d.py             loader, cache, instancing, level of detail, fallback
game/tools/build_art.py           runs Blender and the converter only for assets whose script changed
```

The build must be repeatable: one command rebuilds any asset. If a person edits a `.blend` by hand, mark that asset
`source: blend` in a small manifest so the script never overwrites their work.

### How to build shapes in Blender so they do not look like primitives

- **Start from reference, not from a primitive.** For each asset, first write what it is, who made it, from what, how old
  it is and what happened to it. Then draw a front and side silhouette (curves are fine) and judge that silhouette in black.
- **Organic rock and terrain features:** block out with several overlapping masses, voxel remesh, cut with large tilted
  planes, displace with layered noise at three scales, add strata by displacing along one tilted axis, then decimate to a
  game mesh and bake the high detail into a normal map. A sphere with noise on it is not a rock.
- **Trees:** grow the trunk and branches with curves or a space-colonisation script, skin them, add root flare and broken
  stubs. Foliage is clusters of leaf cards or small leaf meshes with normals bent outward, never a solid blob.
- **Architecture:** build it as a carpenter would: posts, beams, rafters, boards, shingles, stones, each a separate piece
  with small variation from a seeded random. Merge afterwards.
- **Cloth:** use the cloth solver or hand-shaped curves with gravity folds, pins and seams. Give it thickness.
- **Machines and ships:** panels, seams, rivets, pipes, hinges, vents, handles, straps. Boolean cuts with bevels and clean normals.
- **Characters:** proper base mesh, sculpted forms, real clothing with thickness, armature, weights, baked animation.
- **Geometry Nodes** for scattering, rope, chains, shingles, bricks, fences and grass.
- Weighted normals on hard surfaces. Smooth shading with marked sharp edges.

### Materials and textures

- Build one library of about 20 hand-painted-looking procedural materials in Blender, shared by everything: rough stone, cut
  stone, sandstone, red canyon rock, mossy rock, glazed clay, plaster, planks, bark, logs, thatch, shingle, brass, iron,
  painted tin, canvas, glass, crystal, bone-like stone, soil, sand, snow. Bake them.
- **Trim sheets and tiling sets** for architecture and terrain. **Unique bakes** only for landmarks, ships and characters.
- Maps: colour, normal, and one packed map (R ambient occlusion, G roughness, B metalness). A glow map only where needed.
- Vertex colour stays useful: use it for tint, wetness, moss amount and wind strength on top of textures.
- Texture density: about 256 px per metre on things you walk up to, 128 for buildings, 64 for things only seen far away.
- Check colour space once, carefully: a colour that looks right in Blender must look the same in the game.

### Shader work in `look.py`

- Add a textured path to the existing world shader: colour, tangent-space normal, roughness and occlusion. Keep the painted
  warm-light, cool-shade ramp, the planet haze, the soft shadows, the lamps and the rim light, so old and new sit together.
- The alpha channel of vertex colour is already used to mark stone, wood and leaves. Do not break that for old meshes.
- Keep Low quality and `COZY_SIMPLE=1` working: they may drop normal maps, and they must still look intended.
- The frame is mostly limited by pixels, not by triangles (`production/qa/evidence/M0/baseline.md`). So prefer real geometry
  and baked light over heavier per-pixel work, and avoid large see-through surfaces.

### Contracts with the existing game

- Gameplay positions, colliders, doors, prices, points, rules, controls, saves and music do not change.
- Functions in `facades.FACADES` build in a local frame (x right, y away from the visitor, z up, front faces -y) and
  **return the distance to the front door**. `world._hall_door` depends on it.
- The player walks on `Terrain.height`, not on the mesh. New ground features must follow that function or get colliders.
- `ahead.py` builds halls and cities in slices from a second thread. Loading there must not draw with the graphics card.
- Ship designs still take the eight paint jobs: use colour masks (hull, second hull, trim, accent) rather than baked colour.
- Every replaced object keeps its old builder as a fallback until its stage is approved, behind one switch.
- Update the galaxy map pictures (`tools/render_worlds.py`) and planet films after the landmarks change.

---

## 5. How to work on every asset

You are making art through scripts, so your first result will usually look crude. Plan for many rounds.

1. **Brief.** Five lines: purpose, story, silhouette, materials, the one memorable feature.
2. **Silhouette.** Three clearly different options as black shapes. Pick one and say why.
3. **Blockout.** Masses only. Put it in the real game at real scale and look at it from the player's eye.
4. **Second shapes.** Structure, layers, openings, supports.
5. **Third shapes and wear.** Cracks, bolts, moss, repairs. Clustered, with calm areas.
6. **UV, bake, texture.**
7. **Blender review renders:** neutral light, turntable of 4 views, one close-up, one with the planet's own light.
8. **In-game shots:** from the approach path, at 3 m, from far away or orbit, by day and by night.
9. **Critique in writing before you show anyone.** Answer: Which primitive can I still see? Where does the eye land? What
   is the weakest 20%? Would this look at home next to the best asset we have?
10. **Fix the weakest part and repeat from the right step.** At least three rounds for a landmark, a ship or a character,
    two for a normal prop. Then ask `art-director` for a review with the pictures.

Never batch-produce fifty mediocre props. Finish a few to the target level, then use them as the standard for the rest.

**The primitive test (blocking).** Hide the texture and look at the plain grey model. If a person would describe it as "a
ball on a cylinder" or "a box with a roof", it fails, whatever the texture looks like.

---

## 6. Technical limits (proposals: measure in R1, then let the owner decide)

The reference machine is this PC: Intel integrated graphics, 1600x900, High, about 42 to 51 FPS in the villages today.

| Item | Proposal |
|---|---|
| Frame rate | No scene more than 10% below the current build on High. Low stays smooth |
| Signature landmark | 40,000 to 80,000 triangles near, with two lower levels |
| Village building | 6,000 to 15,000 near |
| City house | 2,500 to 6,000 near, under 500 far, built from a shared kit |
| Prop | 200 to 3,000 |
| Tree | 3,000 to 6,000 near, 600 middle, flat card far |
| Character | 4,000 to 8,000, up to 40 bones, one 1024 texture set shared by variants |
| Ship | 20,000 to 40,000, one 2048 set with paint masks |
| Textures | None over 2048 px. Aim for under 400 MB in graphics memory in the worst scene |
| Draw calls | Not above today in any scene. Merge by material, use instancing for repeats |
| Start-up | Not slower than today (about 8.7 s). Loading finished files should beat building shapes in code |
| Download | Under about 300 MB for the zip (89 MB today) |

Use levels of detail everywhere, and check that the switch is not visible while walking.

---

## 7. The worlds

Names, ids, palettes, roles, landmark ideas and layout stay (`design/art/planets/`, art bible section 4.4). Redesign the
*form, material and light* of all of it. For each world: ground and geology, plants, the signature landmark, the village
(landing pad, kiosks, gate, lamps, signs, path), the small story places, the sky and air, and the view from orbit.

**Shared by all worlds**
- **Ground.** Sculpted relief baked into textures, blended by slope and height: soil, grass, gravel, bedrock. Real cliffs and
  outcrops as placed Blender meshes. Worn paths between the places people walk. Pebbles, tufts and debris near edges.
- **Landing pad.** A real one: worn planks or stone in an iron ring, scorch marks, tie-down rings, a hand-painted number, a
  windsock, fuel cans, a lamp on a pole. One design language, with local materials for each world.
- **Kiosks and stalls.** Timber frame, cloth awning with folds, shelves with goods, a hand-lettered sign, a lantern.
- **Signs.** Physical objects with carved or painted letters. Replace the floating name plates wherever a real sign can do
  the job, and show floating text only when the player looks at the thing from close by.
- **Travel gate.** One ancient device found on every world: weathered stone and brass rings, partly sunk, quietly humming.
- **Old builders.** The vanished stone civilisation gets one consistent visual culture: proportions, joints, one carved motif.
- **Orbit.** Each planet needs a broken, interesting outline: ridges, a bitten edge, a crater, tall trees, a drifting piece.
  It must not look like a ball with toys on top.

### 7.1 Hearth: home
Feeling: coming home at golden hour. A forest clearing on a tiny, old, mossy world.
- **Geology:** warm grey granite with moss, round river stones, a spring that feeds the pond.
- **Great tree:** ancient, leaning, hollowed. Huge root flare you can walk among, scars, a broken limb, shelf fungus, a rope
  swing, lanterns and a small ladder to an old lookout. Real branching and real leaf clusters with light coming through.
- **Cabin:** log walls with notched corners, moss and shingle roof, a stone chimney with soot, a porch with a chair, boots,
  firewood, a telescope, and a patched window. It looks lived in by a traveller.
- **Campfire:** stone ring, charred logs, embers, a kettle on a tripod, log seats with worn tops. The fire is layered,
  animated flame shapes, not a cone.
- **Cabin inside** (`home.py`): beams, plank floor with a rug, a desk with maps, shelves, bed with a quilt, trophies, the
  profile board as a real cork and wood board, the wishlist gallery as framed pictures, the collection case, and good
  places for all bought furniture. Pools of lamp light, dusty sunbeam.

### 7.2 Lumen: discovery
Feeling: a quiet observatory garden at dusk.
- **Geology:** dark violet slate in thin sheets, split open by crystal growth from below. Crystals push the slate aside.
- **Crystal crown:** real crystal habit: hexagonal prisms, uneven clusters, twinned and broken points, cloudy base, clear
  tips, inner fractures. Dimmer than now and brighter at the edges.
- **Match arena:** an old round astronomical instrument set in the floor: brass inlay, engraved star map, worn steps. The
  card stands in a mechanical frame with moving arms. PASS and WISHLIST arrows become physical, lit pointers.
- **The sword:** a beautiful first-person object: wrapped grip, engraved blade, worn guard. The player sees it all the time.
- **Catalog monolith:** a tall archive machine of slate and brass with a glowing icon wall and little drawers.
- **Hidden Gems cave, telescope, comet beacon:** a geode you walk into; a serious brass instrument on a geared mount; a
  fragile antenna made from salvaged parts.

### 7.3 Bazaar: points shop
Feeling: a desert market town in late sun.
- **Geology:** wind-cut sandstone with fine strata, undercut mesas, ripples, drifts piled against walls.
- **Star Shop:** adobe and carved sandstone with buttresses, small deep windows, a ribbed dome in worn violet tiles, and a
  hammered gold star with visible seams and supports. No cross.
- **Four shops:** hangar with a sliding door, crane and ship parts; paint workshop with splashed walls and pigment jars;
  furniture maker with wood shavings and half-built chairs; trail stall with coloured flames in glass.
- **Town life:** patched awnings on ropes, rugs, clay jars, crates, cables, lamps, a well, shade sails across the square.
- **Inside** (`shophall.py`): a warm trading hall with Astra's counter, a ship slowly turning on a repair stand, real display
  furniture for every category, and light that leads the eye from one corner to the next.

### 7.4 Ironpeak: PvP
Feeling: a red canyon where a giant left a sword in the rock.
- **Geology:** iron-red layered rock, vertical fractures, hexagonal columns, scree slopes, dust in the air.
- **Sword and boulder:** keep the sketch idea. A forged blade with hammer marks, fullers, chipped edges, heat colours and an
  engraved guard. The boulder has really split under the force: slabs pushed outward, rubble, wedged fragments, "PVP WORLD /
  ENTER" cut by a chisel. The door is the crack.
- **Around it:** training posts, a weapon rack with sport blades, torn cream and wine banners, stone seats, ember braziers.

### 7.5 Hollowmoon: horror
Feeling: a storybook graveyard hill in green fog.
- **Geology:** black slate and peat, sunken graves, roots, still water in the hollows.
- **Skull:** keep the sketch idea, sculpt it properly: brow, cheekbones, eye sockets with depth, nasal cavity, worn teeth,
  carved from one hill of stone, half swallowed by earth, roots and moss. Eyes are a deep faint glow, not green ovals. The
  mouth holds a real porch with lantern light. The "1865 / ENTER" tombstone is cracked and leaning.
- **Around it:** twisted trees with believable branching, iron fence, rounded graves with small jokes on them, crooked
  lamps, the leaning tower, the friendly grinning creature as a proper sculpted character peeking from behind a grave.
- **Fog** in layers near the ground, with light shapes in it.

### 7.6 Bloomfall: open world
Feeling: a meadow after rain with one impossible flower.
- **Geology:** pale limestone under thick grass, small streams, wet stones.
- **Lotus gate:** petals with veins, curled edges, thickness, water drops, colour from deep rose to cream, some torn or
  fallen into the pond. The stone arch is dry-stacked, mossy, with roots and flowers growing through it.
- **Plants:** real grass clumps in several species, wild flowers in drifts, reeds, lily pads, blossom trees with falling petals.
- **Colour:** much deeper greens than now, pink only as the accent, no white glare.

### 7.7 Kettle: cosy
Feeling: an autumn village around a teapot nobody finished.
- **Geology:** clay banks, terraced fields, dry-stone walls, fallen leaves in drifts.
- **Tea House:** a colossal old ceramic pot: glaze with crackle, drips, chips that show raw clay, repaired cracks filled with
  gold, a woven handle wrap, a stained spout with real steam. People built a timber porch, round door, windows, balconies
  and a chimney into it. The base is sunk into soil with pumpkins and moss.
- **Around it:** a working windmill with cloth sails and gears, mushrooms with gills, torn caps and wet stems, a small
  orchard, laundry lines, beehives, a wheelbarrow.

### 7.8 Tessera: puzzle
Feeling: old machines that still solve themselves.
- **Geology:** the ground is a giant eroded mechanism: cut slabs, sliding plates, seams of light, water in the channels.
- **Observatory:** cut stone blocks with precise joints, a copper dome with patina and an open slit, a huge geared brass ring,
  visible drive train, engraved scales. The floating cube is made of interlocking pieces that slowly rearrange.
- **Rule:** the only world with straight lines and symmetry. Make it feel ancient and exact, not like toy blocks.

### 7.9 Skyhop: platformer
Feeling: how high can you get?
- **Geology:** tall pale sea-stack pillars, hollowed by wind, with turf on top, nesting holes, hanging roots, waterfalls that
  turn to mist.
- **Stepped tower:** a natural stack that people climbed for generations: carved steps, rope bridges, ladders, pulleys, flags,
  kites, wind bells, a wind vane at the top.
- **Avoid:** question blocks, pipes, coins on the outside, or anything that recalls a famous platform game.

---

## 8. Inside the genre halls (`halls.py`, `interiors.py`)

Keep the floor plans, game boards, mini-games, colliders and exits. Rebuild everything visible. Large rooms need columns,
beams, ceiling structure, level changes, furniture groups and dark corners, so they do not read as empty boxes.

| Hall | Direction |
|---|---|
| The Abandoned House | Victorian timber house. Peeling wallpaper with damp stains, warped floorboards, a carved staircase, a library with a rolling ladder and individually varied books, dust sheets over recognisable furniture, a ballroom with a fallen chandelier. Moonlight through dirty glass |
| The Duel Hall | A sunken stone arena. Worn sand, carved gate, cloth canopies, statues of duellists with real poses and drapery. The crowd has simple but real figures, not dots |
| The Explorer's Lodge | A valley behind a timber lodge: maps, globe, rope, specimen drawers, then real landscape with cliffs, river, bridge, forest, waterfall |
| The Kettle Tea House | Brick, tile and dark wood under a timber roof. Hanging herbs, copper pots, tiled stove, hundreds of tins, mismatched chairs, steam in lamp light |
| The Clockwork Observatory | Brass and blue enamel. Meshing gears that really turn, an orrery with bearings, star charts, ladders, a great telescope |
| The Sky Gym | Floating islands with believable undersides of rock and roots, rope nets, canvas trampolines with stitched edges, wooden scaffolds, wind socks |

## 9. The six cities (`cities.py`, `citylife.py`)

This is the weakest part of the game and the biggest job. **Build one modular kit per city** in Blender: wall pieces, corners,
windows, doors, roofs, chimneys, balconies, stairs, shop fronts, fences, paving, kerbs. Snap them on a shared grid so the
existing layout code can use them.

Aim for 25 to 40 pieces per kit, six or more finished house types, and variation by floor, roof, colour, wear and clutter.
Streets need camber, kerbs, drains, worn paving, puddles, and things leaning on walls. Remove the modern dashed road line
from every city except Prism City. Every city needs a skyline of its own and one great central building.

| City | Direction | Centre |
|---|---|---|
| Hollow Town | Crooked slate-and-timber houses leaning over narrow lanes, fog, green lamps, warm windows | The Old Chapel: abandoned, roof open, ivy, no crosses |
| Ironhold | Red-stone fortress town of craftsmen and athletes: walls, stairs, forges, cloth, wide training yards | Champions' Ring |
| The Wildlands | Real wilderness with a frontier village: log houses, boardwalks, a lake with a pier, forest, a stone circle | Frontier Village |
| Kettleton | Half-timbered cottages, bakeries with bow windows, flower boxes, canals, string lights, bunting | Teapot Fountain |
| Prism City | A night city of dark glass, rain-wet streets, layered bridges and thin lines of light. Light used sparingly, so it stops looking like coloured rectangles on boxes | The Great Cube |
| Bounce Town | A playful hillside town of curved plaster, tiled domes, rope bridges, canvas slides and pads. Joyful and well made, not candy plastic | The Flag Tower |

All named places and shrines (Raven Square, Mirror Lake, Smithy Square, the Hedge Maze and the rest) get their own designed
set piece. Read the full list from `CITIES`.

## 10. Characters and animals (`citylife.py`)

Replace every figure. They need **real body language**: a proper base mesh, weight on one leg, hands, clothes with folds and
thickness, and a clear silhouette. About 1.6 m tall, slightly stylised proportions, expressive but simple faces.

- **Kinds to design:** cloaked lantern keeper, ghost, knight, squire, robot, jelly, critter, traveller, plus the named
  shopkeepers and quest givers (Astra, Kestrel, Old Juniper and the others found in the code).
- **Animals:** cat, deer, rabbit, sheep, pigeon, the puzzle cube creature.
- Ghosts are torn, weightless cloth with a soft inner light. Robots are repaired machines with joints and wires. Critters are
  dressed animals with real fur shapes and paws. Jellies are translucent creatures with something floating inside.
- At least 4 body variants per common kind, with clothes and colour variation.
- **Animation:** idle (2 variants), walk, talk, wave, look at the player, sit, and one job action per role. Blend between them.
  Use one shared skeleton where possible, bake in Blender, and check that skinned animation loads through the chosen file
  route, because the rock test did not cover it.

## 11. Ships (`ships.py`)

The ship is the player's face, so it gets hero treatment. Redesign all nine, keep names, prices, ids and idea:
Copper Acorn, Night Manta, Comet Needle, Paper Lantern, Star Whale, Moon Saucer, Bumble Hopper, Prism Shard, Tea Clipper.

- Each is a **handmade exploration craft**: visible frame, riveted or stitched panels, access hatches, pipes, straps, cargo,
  landing legs with working joints and scuffed feet, a ladder, a real cockpit with seat, dials and a lamp behind the glass.
- One clear silhouette each, recognisable at 64 px. One charming flaw each: a dent, a patch, a mismatched panel.
- Copper Acorn first, and best: every player starts with it. Hammered copper cap, wooden hull ribs, brass ring, canvas pack.
- Paint jobs by mask. Worn paint shows metal at the edges in every colour.
- Moving parts: legs fold, nozzles gimbal, flaps move, antenna wobbles, dust when landing. Engine flames are shaped,
  layered and animated.

## 12. Shop items and cabin furniture (`decor.py`, `store.py`)

Remodel every item in the catalogue, same ids and prices: Star Aquarium, Neon Jukebox, Arcade Cabinet, Brass Telescope,
Cloud Beanbag, Ringed Planet Lamp, Crystal Bonsai, Model Rocket, Little Piano, Starfruit Tree, and all keepsakes. Each one
should be something a player saves up for. Render the shop pictures again from the new models in Blender.

## 13. Space, sky and light

- **Sun:** a living surface with slow movement, corona and soft flares. No flashing.
- **Planets from afar:** air with depth, moving cloud layers, night-side lamps in the villages.
- **Rock belt:** varied fractured rocks with craters and ice, a few wrecks and small secrets.
- **Rings:** real grains and gaps close by.
- **Space sky:** keep the painted sky, deepen the darks, add slow parallax dust.
- **Planet skies:** layered clouds with lit edges, weather that fits each world, a neighbour planet with real surface detail.
- **Light:** bake ambient occlusion into every asset and bounce light into interiors. Choose for every view one key light, one
  ambient colour and up to three warm lamps. Grade each world so blacks stay readable and whites keep colour.
- **Air:** height fog, light shafts, dust, pollen, embers, steam and rain where they fit, light enough for this PC.

## 14. Interface and signs

The interface is the strongest part. Do not restart it. Make it fit the new world: brass, dark wood, paper and engraved
lines instead of flat violet plates, item pictures from the new models, the same readable text sizes. Boards inside the
world become physical objects with frames, nails and lamps. The title picture gets repainted or rendered from the new assets
at the end, so it shows the real game.

---

## 15. Stages and gates

Before each stage: backup. After each stage: pictures before and after from the same camera, a frame-rate table, a short
Hebrew report to the owner, then **stop and wait for his yes**.

| Stage | What | Gate |
|---|---|---|
| **R0 Pipeline** | ADR-0002. Exporter, converter, loader, textured shader path, levels of detail. One rock, one door and one lamp shown on a real planet in the real game, in the `.exe` build as well | Three assets in the game, frame rate, the owner's answers to section 1 |
| **R1 Proof of quality** | **One small corner of Hearth taken all the way:** ground, great tree, cabin outside, campfire, pad, the Copper Acorn, one character. Nothing else | the owner and Yuval compare it with today and with the target. **If this corner is not clearly at the new level, do not continue: fix it or change the method** |
| **R2 Library** | Materials, rocks, trees, plants, pad, kiosks, signs, gate, lamps, props | Asset sheet and all in-game shots |
| **R3 Hearth** | The whole planet, the cabin inside, furniture | Walk-through |
| **R4 First landmarks** | Hollowmoon, Ironpeak, Bloomfall | Each beside its sketch |
| **R5 The rest** | Lumen with Game Match, Bazaar with the shop, Kettle, Tessera, Skyhop | Each world |
| **R6 Characters and animals** | All kinds, rigged and animated | Line-up and film strips |
| **R7 Ships and shop items** | Nine ships, eight paints, all furniture and keepsakes | Turntables and in flight |
| **R8 Halls** | Six halls and the Star Shop | Each room |
| **R9 Cities** | One city complete first (Kettleton), then the other five | Kettleton alone, then the rest |
| **R10 Space, light, interface, title** | Sections 13 and 14 | Full tour |
| **R11 Release check** | Performance, memory, start-up, all features, Windows build | Final report and zip |

R1 is the most important stage. It is where everyone finds out whether this method really reaches the target. Spend the time
there, and be honest about the result.

---

## 16. How to check

- See the test switches in `game/cozy/autotest.py` and the notes in `active.md`. Useful ones: `COZY_VIEWS`,
  `COZY_GROUND_ONLY`, `COZY_TERRAIN_SHOTS`, `COZY_SHIPSHOT`, `COZY_DOORS`, `COZY_LUMEN`, `COZY_BAZAAR`, `COZY_HUB`,
  `COZY_HALLS_ONLY`, `COZY_CITY_ONLY`, `COZY_SHOP_ONLY`, `COZY_PANELS`, `COZY_MOTION`. Add new cameras when you need them.
- Always run with a timeout: a crash at start-up waits on a message box.
- Independent picture runs may go side by side. Measure frame rate with `tools/perf_baseline.py` with one game alone, plugged in.
- Unit tests must pass: `tests/unit/landing`, `match`, `shop`.
- Look at every picture you rely on. Save them in `production/qa/evidence/<stage>/`.

### Definition of done, for every asset

- [ ] Passes the primitive test in plain grey.
- [ ] Clear black silhouette at 64 px (landmarks, ships, characters).
- [ ] Three levels of shape, with calm areas.
- [ ] Material is recognisable without its colour.
- [ ] Shows how it was made, how it is used, and how it aged.
- [ ] Joins the ground or its neighbours believably.
- [ ] Belongs to its planet, and could not be moved to another one unnoticed.
- [ ] Holds up at 1 m, at 10 m, and from far away.
- [ ] Good by day, at night, on Low and in simple mode.
- [ ] Inside the limits, no visible level-of-detail jump.
- [ ] Gameplay, collision and doors unchanged.
- [ ] Original, not recognisable from any other game.
- [ ] Reviewed by `art-director` with real in-game pictures.

### Do not

- Do not wrap old primitive shapes in a new texture and call it a redesign.
- Do not add noise, glow, bloom or clutter to hide weak shapes.
- Do not use the same bevel, the same noise or the same crack pattern on everything.
- Do not replace everything at once. The game stays playable after every single step.
- Do not mark your own work as finished without pictures, and say clearly which parts still look weak.

---

## 17. Start here

1. Read the files in section 1 and play through the picture sets.
2. Make a backup.
3. Write ADR-0002 (Blender pipeline, textures, new limits) as a proposal, and send the owner the three questions from section 1,
   in Hebrew, as simple choices.
4. While waiting, build R0 as a separate test, without replacing anything.
5. After his yes, do R1: one corner of Hearth, taken all the way. Show it, and stop.
