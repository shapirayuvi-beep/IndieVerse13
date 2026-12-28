# ADR-0002: Make the world art in Blender, with baked images

## Status
Accepted on 2026-12-24. Yuval asked for the redesign and wrote in the chat that the owner approves; the owner did not write it
personally. Yuval has since said the project is Yuval's and approved starting stage R1. The new limits below are still a
proposal: they are measured in stage R1 and decided then.

## Date
2026-12-24

## Context
Everything in the game was built in Python from balls, boxes and cones with flat vertex colours. The team judged the result
as far below the quality it wants, and the earlier art pass (M2 to M10) showed that more polish on that method does not fix it.
Blender 5.3.1 is already on the PC. No other tool is needed.

## Decision
- World art is made by scripts in `art/` that run in Blender in the background. `game/tools/build_art.py` rebuilds what changed.
- Blender writes positions, normals and image coordinates as `.npz`; the tool turns them into Panda3D `.bam` files.
  `.glb` was rejected: Panda3D loaded it turned on its side and without vertex colours. `.obj` also arrived turned.
- Each model has three images: colour, normal, and one packed image (occlusion, roughness, metal). Normals are stored in the
  model's own space, so no tangents are needed. Such a model must not be flattened into another mesh. Tiling wall and ground
  images and animated characters will need tangent-space normals: that is work for stages R2 and R6.
- `look.textured_shader()` is the world shader with those images added. Sun, cool shade, shadows, lamps and haze are the same
  code, so old and new things sit in one light.
- `cozy/assets3d.py` loads a model once, shares it, and picks a lighter mesh with distance. If a file is missing it returns
  None and the caller draws the old shape.

## What it changes in the art bible
Sections 6 (vertex colour only), 8 (no imported model files) and 11 (no normal maps or texture sets) no longer hold for models
made this way. Originality, palettes, silhouettes, and the ban on photo textures stay. After R1 was approved the new rules became
section 22 of the art bible.

## Proposed limits (measure in R1)
No scene more than 10% slower than before on High; no image over 2048; under about 400 MB of images in the worst scene;
start-up not slower; Windows zip under about 300 MB. Triangles for each kind of thing: `BLENDER_REDESIGN_PROMPT.md` section 6.

## Consequences
- Better shapes and real materials, and loading should replace slow building in code.
- The download and graphics memory grow. The build needs Blender on the PC that makes art, never on a player's PC.

## Added in stage R1
- Images ship as `<set>_col|_nrm|_orm.txo.pz`, already packed for the graphics card (DXT1; DXT5 for cut-out leaves and ground).
  The PNG originals stay in `art/textures/` and never go into the game folder.
- Leaves and grass use `look.leaf_shader()`: cut out by a picture, moving in the wind, sun shining through. The shadow pass
  cuts them out too. Hearth's ground uses `look.ground_shader()`: three repeating images and worn paths.
- `hearth_art.py` holds everything of Hearth in the new look. It is used only with `COZY_ART=1` and only if every file is there;
  otherwise the old shapes are built.
- A ship's pieces are grouped by colour slot, so the shop's eight paint jobs repaint the one model.
- Measured: 14 to 20% slower on High and 19 to 26% on Low, over the proposed 10%. Images take 53 MB packed. Whether to accept this or
  cut further is decided at the R1 gate. Numbers: `production/qa/evidence/R1/report.md`.

## Added in stage R2
- `_nrm` ships as two channels (RGTC), its third rides in the alpha of `_orm` (DXT5). DXT1 had broken directions by up to 35 degrees.
- 4x window smoothing is for Ultra only: FXAA already smooths edges, and the window smoothing cost up to half of each frame.
- `assets3d.warm_up()` reads all files on four threads. `build_art.py` locks itself, so two builds cannot run together.
- One set of images can serve a family of models. Things seen often have four shapes, chosen by their place, so old layouts stay.
- Open: disk size. One world uses about 207 MB; sizes must come down before the next worlds. Numbers: `production/qa/evidence/R2/report.md`.

## Added in stage R3
- Images ship at half the size they are painted (`half` in `build_art.py`); before and after pictures showed no visible loss, and disk use fell by more than half. The full-size PNGs stay in `art/textures/`.
- `home_art.py` holds the cabin inside. `Set` collects copies of models and melts those that share images and stand the same way round into one mesh, because directions are stored in each model's own space and cannot be turned after melting.
- `assets/models/feet.json` (written by `build_art.py`) says where furniture touches the floor, so the soft shade is ready at once.
- Shop pictures: `game/tools/render_shop_art.py` renders the shipped models into `assets/shop/art/`. The older pictures stay for the old look.

## Added after stage R3: speed
- Most of a frame was the number of separate meshes and corners, not the painting: a 160x90 picture took nearly as long as 1600x900. `perf_why.py` shows both.
- `melt.py` joins copies that share images. Each corner carries how its piece was turned (column `turn`, a quaternion) and the painted-directions shader turns
  by it, so copies facing any way can share one mesh. This lifts the limit noted under R3. A lone model has no such column and reads "no turn".
- Outdoors a group keeps the models' fine-to-light steps. Models that move or get repainted stay by themselves.
- `melt.FarWorlds`: from another world, big meshes use fewer triangles over the same corners, and pieces under 5.5 m are left out. Everything is back 175 m before landing.
- `COZY_NOMELT=1` turns the outdoor joining and the far worlds off, for comparing pictures.
- `build_art.py` stores triangles in an order that suits the card's memory for corners; `--models` repacks the models without the images.
- Outcome: cabin at or near the old speed, outdoors 12 to 27% slower on High and 14 to 61% on Low. Numbers: `production/qa/evidence/R3-speed/report.md`.

## Added in stage R4: other worlds

- Landmarks as big as a house wear one 2048 image, about 1 cm to a dot at best, so near the eye they also get the grain of the ground's rock image (`look.stony_shader`). No new files.
- The ground images of Hearth serve the other worlds in other colours (`LAND` in `worlds_art.py`), so a new world costs no ground images.
- The shadow map is drawn in every second picture; in between it stays with the place it was drawn from. Things that move by themselves have a shadow that is one picture late.
- A world seen from another world is one mesh for each image set (`melt.from_afar`).
- Colours of single parts (leaves) are now kept when copies are joined; before, a whole group took the colour of its first tree.
- Shade images (`_orm`) of 2048 sets ship at 512, directions at 1024, colour at 2048. The zip went from about 328 to 289 MB (limit 300).
- Outcome: the three villages take 1.3 to 1.8 times as long to draw as in the old game. Numbers: `production/qa/evidence/R4/report.md`.

## Added in stage R5: the last five worlds

- Kettle, Tessera, Skyhop and Bazaar are placed by `worlds_art.py`; Lumen and Game Match by `lumen_art.py`. A world wears the new look only when all its models are there; Game Match follows Lumen.
- A Blender script writes places the game needs on the model as tags: `hub` (windmill), `spout` (steam), `vane` (wind vane), `mid` (stones of the puzzle cube). `assets3d.load` keeps them.
- The puzzle cube is seven models under one turning node; the windmill's sails and the wind vane are models of their own, because joined copies cannot move.
- Direction images (`_nrm`) ship at 512; only the sets in `FINE` (`build_art.py`), the great landmarks and what is held near the eye, stay at 1024. Corners are rounded to 1 mm on buildings and their directions to about a degree.
- `studio.thicken` gives a thin sheet its thickness: Blender's own "recalculate outside" turned some thin sheets inside out.

## Added in stage R6: people and animals

- **Movement lives in an image.** `art/lib/moves.py` describes bones and movements in plain numbers; `build_art.py` works out 24 pictures of each movement and writes, for each bone, a turn and a shift into `folk_moves.txo.pz`. The vertex shader reads and blends them (`game/cozy/folk.py`). A street full of people costs the processor nothing between two changes of movement. Panda's own `Actor` was not used: it moves the skin on the processor, or needs a matrix list for every figure, and has no loader for our files.
- Corners carry four bones and four weights as bytes (columns `joint`, `weight`). Colour channels are masks: red and green mark cloth the game may dye, blue how far the head's turn reaches, low alpha what shines by itself.
- Variants share one 1024 image set and are separate choices of pieces; clothes are painted grey and dyed in the shader.
- Ghosts and jellies are drawn twice, first depth and then colour, so only one clean layer shows. Order: after everything else see-through (`fixed`, 10 and 11).
- The shadow camera has its own state for figures (tag `shade=folk`), and pulls them 1.5 m toward the sun: the map's safety margin is made for buildings and cut the shadow off the feet.
- The simple look has no shaders: figures stand in their rest pose and the game bobs them as before.
- Not covered: the seated onlookers of the arena are part of the hall's mesh (stage R8); travellers on the title screen (R10).
- Shadows and the dark patch at the feet stop 45 m from the player (`folk.SHADE`): the tiny far shadows of a full street cost about 3 ms of processor time per picture, more than the people themselves. See-through figures are drawn twice only near by.
- On Low the city read an empty shadow map and the whole street went dark, in the old look too. `Game._city_shadows` now asks whether shadows are really on.
- To make room in the zip, rocks and small sets ship their colour at 1024 (`PLAIN` in `build_art.py`), and figures store weights in 16 steps.

## Added in stage R7: ships and shop items

- **One shipyard, nine ships.** `art/lib/shipyard.py` holds what every ship shares (sprung legs, engine, portholes, hatch, ladder, seat with dials, paints); each `art/props/ship_<design>.py` builds one ship. A ship is a set of named parts (`part_<name>[.<slot>]`) with a pivot each, not a skeleton: legs, nozzle, flaps, tail and aerials turn as whole pieces (`ships.Moving`).
- **Paint jobs are masks.** The slots `hull hull2 trim accent dark` are separate pieces. The shader repaints a piece from its own brightness against the tag `base_<slot>`; for slots in the tag `mask`, places the metal channel calls bare metal keep their colour, so scratches show metal in every paint job.
- A node that moves is never flattened (its pivot would be lost): the pieces hang under a child named `body`.
- The shop floor shows a 3,600-triangle copy (`far`) of each ship beyond 9 m; outside the shop there is one ship, always in full.
- The engine flame is four shells and three soft knots with their own small shader (`look.plume`): clear at the rim, with folds of light that run along it. Slow waves only, nothing blinks.
- Ship files are read after the start (`assets3d.INDOORS`), except the player's own ship, which is read when it is needed.
- Fallback is unchanged: no `COZY_ART=1`, or a missing file, gives the old ship, old flame and old shop picture.

## Added in stage R8: six halls and the Star Shop inside

- **The layout code runs unchanged, with a pencil that draws nothing.** `halls.py` and `shophall.py` still decide where walls, steps, lamps, things to use and mini-games are. When the new look is on, their drawing goes to `halls_art.Nil`, and `halls_in.py` (tea house, observatory), `halls_out.py` (arena, valley, sky gym), `halls_shop.py` and `halls_art.horror` then dress the room. So the game rules cannot drift from the old look.
- **Dice are thrown even when nothing is drawn**: trees and rocks of the valley come from the same row of random numbers as the colours of the old boards. `tests/integration/halls/test_same_play.py` compares both looks room by room and names the only extra solid things (tea tables and posts, scaffolds, desks and globes).
- **Rooms are melted by squares of the floor** (`Stage`): one mesh for each set of images in each 16 m (34 m in the valley). A room model ships two meshes: the dense one used for baking stays in `art/_out`, except for things under 900 triangles. `WHOLE` lists models whose pattern a lighter mesh would spoil.
- Room light comes from the hall's own lamps plus painted pools of light (`halls_in.pool`) and a baked shade picture on the floor. The sun shines through roofs, so what is inside the lodge is painted darker.
- `melt.join` turns mirrored copies the right way out.
- `tools/peek_hall.py <hall> <folder>` photographs one room in about 20 seconds without the galaxy.
- Fallback: no `COZY_ART=1`, or one missing model of a room, gives that whole room in its old look.
- To pay for the halls in the download, 24 more image sets ship their colour at 1024 (`PLAIN` in `build_art.py`).

## Added in stage R9: cities (Kettleton first)

- **Same pattern as the halls**: `cities.py` and `citylife.py` still decide where everything is and write it down in `Notes`; their drawing goes to pencils that draw nothing, and `cities_art.dress` builds the new town from the notes. `tests/integration/cities/test_same_city.py` compares both looks.
- **A town is four image sets**: walls, street things, ground, great central building, plus small flat house pictures for far away. All models of one set in one square become one mesh.
- **Detail is built only near the player** (`Close`): in slices of 2 ms a frame, 6 ms when it is already needed, dropped 26 m behind. After a jump by the map up to 0.4 s are spent at once, nearest first.
- Models of the towns are packed as `.bmz` (`cozy/squash.py`): smaller in the download.
- Fallback: one missing model gives the whole old city; `COZY_OLD_CITY=1` shows it on purpose.
- `tools/peek_city.py <city> <folder>` photographs a city without the galaxy. `PEEK_QUALITY=low`, `PEEK_WIN="320 180"`.

### The other five cities (2026-12-26)

- Each city is a class in `game/cozy/cities_more.py` on top of `cities_art.Town`; `TOWNS` and `NEEDED` list them. Streets and some house walls come from the Kettleton kit in other colours, which saves download size.
- `One.thin` joins near corners of far pieces; `COARSE` says how far per piece. Too large a step empties a thin piece and the full mesh comes back: check counts after a change.
- Images read only after the start ship as `.txo.xz` and all models as BMZ2 (`squash.py`), smaller but slower to open. Images the start waits for stay `.txo.pz`: xz would save 9% and take about eight times longer.
- `airK` in `look.py` sets how pale far ground gets on top of the fog (1 = as before; 0.15 in The Wildlands).

## Added in stage R10: space, light, interface (2026-12-26)

- **`heavens.py` replaces drawing only**: the rock belt keeps the places of the old belt, melted by sector with three distances; the old `space.belt` stays as the fallback and for the simple look.
- **Noise is looked up, not worked out**: sky, sun and rings read one small noise picture, which pays for the layered clouds.
- **`woodwork.skin` is a subclass of the old `Skin`**, so every page keeps its layout and text sizes. One big board is painted once and each page's board is cut from it; `Skin.ahead` paints shared plates a little per frame after the start.
- **The title is a picture of the game in two depths**, not a live scene, so the start does not get slower.
- Fallback: without `COZY_ART=1` the old violet skin, belt and title come back.

## Added: the title screen as rendered pictures (2026-12-26)
The menu is a still scene, so it is rendered in Blender with full light and shown as layers instead of being drawn in 3D. The orrery is the same every sixth of a turn, so twelve pictures make every turn; each of the six things has eight pictures that melt into each other. Cost: 1.5 MB, about 3 ms a frame. Limit: what turns by itself needs its own pictures.

## Added in stage R11: release check (2026-12-26)

- **The built program shows the new look by itself** (`game/main.py`); `COZY_ART=0` gives the old one. From source `COZY_ART=1` is still needed.
- **Never use `id(node)` as the key of a cache**: Python makes a new wrapper for every copy of a Panda node. Use `melt.key(node)`. Towns kept a new set of thinned meshes on every visit (about 90 MB).
- **One `NodePath` kept from a room keeps the whole room in memory.** Everything a hall collects while it is built is emptied in `Hall._build_room` and `Hall.unload`. Kettleton's tea house kept every room it ever built (85 MB a visit) through its list of guests.
- To look for a leak use a window, not `window-type offscreen`: offscreen, the graphics driver itself keeps released images for a while and points at the wrong cause.

## Added: the lights of a night city (2026-12-27, pilot in Prism City)

- **`nightlight.py` collects what glows while the town is built** (rooms behind windows, neon signs, light cones, pools of light, the glow on the horizon) and hangs it up as a handful of meshes. No new images, so the download does not grow.
- **The mirror looks at a stand-in, not at the town**: a second camera under the street draws one mesh of dark blocks and lit rectangles, 480 x 270 on Low and 800 x 450 above. Walkers and stalls are therefore not in the reflection. It sleeps when nobody is in the city.
- The paving reads that picture by its place on the screen (`_wet_fs`, built from the textured shader; its assertions fail if that shader changes): still puddles by noise, stretched streaks between them.
- `LOW_GRADE` in `post.py` names the places whose colour grade shows on Low too; `<genre>_city` is the grade of a city, `<genre>` that of the hall before it.
- **Hollow Town and Kettleton joined the same day.** `MOODS` in `nightlight.py` holds what differs: the air in the mirror, how wet the ground is, beams, spill, the moon or sun in the mirror. A new city needs an entry there and a grade.
- **Lit windows were hidden from afar in every city**: the flat picture of a wall stood 3.5 cm before its lit panes. `far_lights` hangs them before it, added to the painted glass; weak by day (`DAY`).
- `COZY_PLAIN_NIGHT=1` shows the city as it was, for comparing.
