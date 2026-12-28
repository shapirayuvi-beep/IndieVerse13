# Blender sources

`lib/studio.py` holds the shared shapes, paints and baking. Each `<area>/<name>.py` builds one model from nothing.

    cd game
    py -3.13 tools/build_art.py                     # everything that changed
    py -3.13 tools/build_art.py hearth_door --fast  # one model, small images, for a quick look

Results: `game/assets/models/<name>.bam`, `game/assets/textures/<name>_*.txo.pz` (packed; the PNG originals are in `art/textures/`), and review pictures in `art/renders/` (the grey one is
for the primitive test). `_out/` is scratch. Players do not need this folder.

Several models can share one set of images: build them all in one script and end with `family([...])` (trees, rocks, signs, props).
See-through plants use a painted sheet (`leaf_sheet.py`, `wild_sheet.py`); a model picks its sheet with the tag `sheet`.
`--pack` only packs the finished PNGs again. Directions (`_nrm`) are packed as two channels, the third rides in the alpha of `_orm`:
the common packing broke them into small squares that looked like stains.

The models stand on Hearth only when `COZY_ART=1` is set (`game/cozy/hearth_art.py`). Fixed cameras for before and after pictures:
`COZY_R1=1` (or a list such as `COZY_R1=cabin,fire,o.hearth_pine.10.4`: `o.` looks at a model from 10 m, 4 m above its foot) with `--autotest`, once with `COZY_ART=1` and once without.

`home/` is the cabin inside and the furniture of the Star Shop, `lib/inside.py` its shared shapes. The cabin is drawn by `game/cozy/home_art.py`; its fixed cameras are
`COZY_HOME_ONLY=1` (a young player) or `all` (everything bought), with names after a comma for some views only; `COZY_HOUR=12` makes it day.
After changing shop furniture run `py -3.13 tools/render_shop_art.py` too: it makes the shop pictures from the models.

`worlds/` holds the landmarks of the other worlds and what stands round them; the game places them in `game/cozy/worlds_art.py` (Lumen and Game Match: `lumen_art.py`). `lib/crystal.py` grows crystals and split slate. `lib/sculpt.py` sculpts stone: a shape is a function that
gives the distance to its skin, `Clay` turns it into a dense mesh to chip, push and shade, `finish_landmark` makes the light meshes and the images. `lib/petals.py` makes petals and broad leaves.
`ART_LOOK=front,side` draws the dense sculpture and stops before the baking (half a minute instead of five). `COZY_THINGS=<planet>,<model>:<metres>:<height>,...` with `--autotest`
photographs single models where they stand. In `petals.py` the faces are wound outward by hand: letting Blender guess turned thin petals inside out and baked them black.

`folk/` holds people and animals. `lib/moves.py` has the bones and movements (plain numbers, no Blender needed; after a change there `build_art.py --models` is enough), `lib/body.py` the class `Folk` (pieces, bones,
figures that share images), `lib/dressed.py` heads, hands and clothes, `lib/beast.py` four-legged skins. Kinds, names, tools and jobs are listed in `game/cozy/folk.py`.
Pictures: `COZY_FOLK=<genre>` with `--autotest`, and `,rest` (the other four with a name), `,line` (every kind in a row) or `,film` (strips of a walk and a talk); `COZY_FOLK=shop` for Astra.

`props/ship_*.py` are the nine ships, `lib/shipyard.py` what they share. Forward is +Y, the feet stand at z -1.95. `ART_LOOK=front,back` works here too. In the game, `COZY_SHIPS=<design>[.<paint>[.<trail>]],...` with `--autotest`
photographs ships on the pad and in flight (`COZY_SHIPVIEWS=front,side,back,near,fly,quarter,land,far`; three ships a run are enough). Mouths of the engines, places of the lamps and what each moving part does are in `ships.NEW`.
`tools/render_shop_art.py` also makes the pictures of ships, paint jobs, engine flames and cabin lights (`lib/shop_moods.py`).
`halls/hall_*.py` are the seven great rooms, two scripts each (shell and things), with `lib/rooms.py`; walls have their front to -Y and their foot at z 0. Look at a room in the game with `py -3.13 tools/peek_hall.py <hall> <folder> ["x,y,heading,pitch;..."]`.
`towns/kettle_*.py` is Kettleton (walls, street, ground, fountain), with `lib/town.py`; pieces fit a 4 m street grid. Finished pieces stand one gap away from the origin while baking, because the objects they were made from still lie there and would shade them.
`towns/hollow_*`, `iron_*`, `prism_*`, `bounce_*`, `frontier_*` are the other five cities, with `lib/houses.py`; the `_great` scripts hold large buildings with an image set of their own. Script names must be unique across all folders of `art/`: `build_art.py <name>` builds every script of that name. `build_art.py --squeeze` packs older files as small as new ones.
Look at a city with `py -3.13 tools/peek_city.py cozy <folder> ["x,y,heading,pitch[,z];..."]` (y counts from the gate). Town models ship as `.bmz` (packed by `game/cozy/squash.py`).

## Space (stage R10)

`space/belt_things.py` makes the five belt rocks, the ring rocks, the wrecks, the buoy and the small home in the belt. Look at them with `COZY_HEAVENS=belt` and `--autotest`.

## Title screen (the starkeeper's table)
`art/title/starkeeper.py` renders finished pictures (no baked models). Run Blender with `-b --factory-startup --python art/title/starkeeper.py`; `PART=room|arms|things|bits|look|view`, `ONLY=ship,chart,...`, `ART_FAST=1` for a quick look. The room takes about 12 minutes, the rest about 20. Then `cd game && py -3.13 tools/make_title_table.py`.
