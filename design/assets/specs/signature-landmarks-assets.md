# Asset Specs: signature landmarks

> **Source**: `design/art/planets/`, `design/art/sketches/`, `design/art/concepts/`
> **Art Bible**: `design/art/art-bible.md` §21 (scale 21.4, shape 21.5, materials 21.6, light 21.7, text 21.8)
> **Generated**: 2026-12-23
> **Status**: 12 assets specced / 0 approved / 12 built (3 in M3, 3 in M4, 2 in M5, 4 in M7) / 0 done

Everything is built in code from the game's own shape kit, so the framework's image-generation prompts are left out. Triangle limits are
proposals until M2 measures their real cost.

Rules for every door: it opens the same hall as today, faces the pad, and has a clear 4 m wide path. "Front" is measured from the centre
of the plot toward the pad for solid parts within 45 degrees of the path; two kiosks stand 8.5 to 10.4 m
out on the front sides, and solid parts stay 1.5 m from them. The build function returns the distance to its door.

## ASSET-001: Stone skull and tombstone

| Field | Value |
|---|---|
| Planet | [Hollowmoon](../../art/planets/hollowmoon.md) |
| Category | 3D, built in code |
| Milestone | M3 |
| Size | 17.5 m high, 17 m wide, up to 12 m deep; front no more than 7 m toward the pad |
| Door | Mouth 7 m wide and 4 m high; walk-in door 2.6 by 3.4 m in its middle, at most 6.4 m from the centre |
| Triangles | up to 30,000 |
| Textures | no new images; existing covers and generated text cards are allowed |

**Shape**: Rounded cranium sunk to the cheekbones and tilted back 8 degrees. Deep round eye sockets, a small nose hollow, strong cheekbones that stick out at the sides. Blunt worn upper teeth at the sides of the mouth only, none lower than 3.4 m over the path. Tombstone with a rounded top, 6 m wide, 4.5 m high and 1.2 m thick, leaning 5 degrees, on a mossy ledge. Carved star in a ring on the brow.

**Materials**: Lit stone `#6f7a72`, cracks `#363640`; moss `#4a6250` on the brow and crown; pale chipped edges.

**Light**: Two soft green discs deep in the sockets `#c8eca4`; two amber lanterns inside the mouth; faint green in the tombstone letters.

**Details**: "1865" over "ENTER" on the tombstone; "HORROR WORLD" on a wooden sign left of the path. Two small bats take the place of the O letters in HORROR, as in the sketch. No lower jaw.

**Status:** New shape built in Blender in R4 (`art/worlds/`, `game/cozy/worlds_art.py`, shown with `COZY_ART=1`), waiting for Yuval. Old shape: built in M3 (`game/cozy/signature.py`), waiting for the owner; over the proposed triangle limit, see the M3 report

## ASSET-002: Sword in the boulder

| Field | Value |
|---|---|
| Planet | [Ironpeak](../../art/planets/ironpeak.md) |
| Category | 3D, built in code |
| Milestone | M3 |
| Size | 25 m high; boulder 9 m high and 17 m wide; guard 8 m across; rock front no more than 7 m toward the pad |
| Door | Cleft in the rock, 2.6 m wide, 3.6 m high, at most 6.2 m from the centre |
| Triangles | up to 30,000 |
| Textures | no new images; existing covers and generated text cards are allowed |

**Shape**: One heavy boulder of three fused masses with 4 to 6 deep cracks running from the blade. Blade 4 m wide below the guard, narrowing to 1.8 m at the rock, with a raised spine and three pairs of flame-shaped barbs standing 0.6 to 1 m out from the edges in its upper half. Guard of two upward horns with a smaller flame inside each, and a gem 1.2 m across in the centre. Wrapped grip; the pommel is a small horned crest 2.5 m wide with a dark eye-shaped stone. Leaning 4 degrees.

**Materials**: Rock `#7e3a2e` to `#b26446`; blade iron `#4c4a55` with edges `#a9a3a8`; guard and crest in worn brass `#c8a04a`; gem red `#c4503e`; banners cream `#efe0c2` and wine `#6e2438`.

**Light**: Forge gold in the cleft; thin ember lines along the barbs, brighter near the rock.

**Details**: "PVP WORLD" carved over the cleft, "ENTER" on its lintel. Six cream and wine banners and a low ring of old stone seats around the back. Braziers and banners under 1 m wide may stand up to 9 m toward the pad, beside the path.

**Status:** New shape built in Blender in R4 (`art/worlds/`, `game/cozy/worlds_art.py`, shown with `COZY_ART=1`), waiting for Yuval. Old shape: built in M3 (`game/cozy/signature.py`), waiting for the owner; over the proposed triangle limit, see the M3 report

## ASSET-003: Lotus and stone archway

| Field | Value |
|---|---|
| Planet | [Bloomfall](../../art/planets/bloomfall.md) |
| Category | 3D, built in code |
| Milestone | M3 |
| Size | 15 m high, 22 m across; pond 24 m across at the back and sides, but within 45 degrees of the path its edge stops at 8.9 m; front petals no more than 8.5 m toward the pad |
| Door | Walk-in door 2.8 by 3.8 m inside the glowing arch opening (4.5 by 8 m); arch and door stand in the heart, 3 to 4 m from the centre |
| Triangles | up to 30,000 |
| Textures | no new images; existing covers and generated text cards are allowed |

**Shape**: The stone arch is the highest thing: 15 m to its top flowers and 9 m wide outside, of stacked field stones, standing in the golden heart. Around it a cup of broad petals: inner ones 9 to 10 m high, middle ones 6 to 7 m, outer ones nearly flat. Every petal is a broad oval, at least half as wide as it is long, with one soft tip. The front petals part to open the path. Lily pads on the water.

**Materials**: Petals `#e69cc2` deepening to rose at the base, cream at the tips; stone `#8c7c6c` with moss; yellow flowers in the gaps.

**Light**: Gold glow at the heart, seen on the inner petals as painted light, not as transparency.

**Details**: A 4 m wide line of flush stepping stones runs about 5 m from the pond edge to the door, with water visible on both sides and between them. The pond follows the curve of the ground, with a plain colour when `COZY_SIMPLE=1`. "OPEN WORLD" on a wooden sign at the edge, with flowers for the two O letters, as in the sketch.

**Status:** New shape built in Blender in R4 (`art/worlds/`, `game/cozy/worlds_art.py`, shown with `COZY_ART=1`), waiting for Yuval. Old shape: built in M3 (`game/cozy/signature.py`), waiting for the owner; over the proposed triangle limit, see the M3 report

## ASSET-004: Crystal crown

| Field | Value |
|---|---|
| Planet | [Lumen](../../art/planets/lumen.md) |
| Category | 3D, built in code |
| Milestone | M4 |
| Size | 22 m tallest, five to seven spires, 14 m across |
| Door | No door |
| Triangles | up to 12,000 |
| Textures | no new images; existing covers and generated text cards are allowed |

**Shape**: Six-sided spires leaning outward from one root, the tallest slightly off centre, small ones filling the base. Clean flat faces with a pale edge line.

**Materials**: Violet `#6c62b2` at the base to cyan `#8ee4e0` at the tip.

**Light**: Glow from inside, stronger to the tip; faces never plain white.

**Details**: Bearing 240, 22 to 25 m from the pad: behind the arena and to one side, on ground that is nearly level. Takes in the smaller crystal cluster of today.

**Status:** Built in M4 (`game/cozy/lumen.py`), waiting for the owner; within the triangle limit

## ASSET-005: Game Match arena

| Field | Value |
|---|---|
| Planet | [Lumen](../../art/planets/lumen.md) |
| Category | 3D, built in code |
| Milestone | M4 |
| Size | Ring 8 m across, centred 12 m from the pad at bearing 214; card 3 m high; arrows 1.4 m high |
| Door | Walk-up; the same action starts Game Match |
| Triangles | up to 10,000 |
| Textures | no new images; existing covers and generated text cards are allowed |

**Shape**: Three shallow round steps with brass inlay, flush in the middle. A stone pedestal with the sword floating over it, the game card floating behind, one arrow on each side.

**Materials**: Dark violet stone, brass `#c8a04a`, card frame in gold.

**Light**: Gold on the card frame and arrows, a small light on the pedestal.

**Details**: Left arrow is pass, right arrow is wishlist, as in the game now. Arrows differ in shape as well as side: a plain arrow and an arrow with a heart.

**Status:** Built in M4 (`game/cozy/lumen.py`), waiting for the owner; within the triangle limit

## ASSET-006: Catalog monolith

| Field | Value |
|---|---|
| Planet | [Lumen](../../art/planets/lumen.md) |
| Category | 3D, built in code |
| Milestone | M4 |
| Size | 7 m high, 3.4 m wide; turntable 2.4 m across; 8 to 9 m to the right of the arena centre, at bearing about 179, 15 m from the pad, facing the pad |
| Door | Walk-up; the same action opens the catalog |
| Triangles | up to 8,000 |
| Textures | no new images; existing covers and generated text cards are allowed |

**Shape**: Tall slab narrowing to the top, with a screen of 3 by 4 rounded icons. In front a round turntable with a small model turning between two arrows.

**Materials**: Dark stone, brass edges.

**Light**: Screen in soft lilac; icons as small painted pictures.

**Details**: "CATALOG" carved across the top. Icons use the existing covers, not new images.

**Status:** Built in M4 (`game/cozy/lumen.py`), waiting for the owner; within the triangle limit

## ASSET-007: Star Shop dome

| Field | Value |
|---|---|
| Planet | [Bazaar](../../art/planets/bazaar.md) |
| Category | 3D, built in code |
| Milestone | M5 |
| Size | 20 m to the top of the star, 24 m wide with the awnings; front no more than 7.1 m toward the pad |
| Door | Arched door, 2.8 m wide, 3.8 m high |
| Triangles | up to 20,000 |
| Textures | no new images; existing covers and generated text cards are allowed |

**Shape**: Low wide hall with rounded corners, a round drum with small windows, a ribbed dome 13 m across. Awnings step down on both sides. A plump five-point star, 5 m across, on a short brass stem.

**Materials**: Sandstone `#e2c288` with `#9a6e4a` bands; dome deep violet `#5b3a86`; star `#e8b44e`.

**Light**: Star glows softly; door and drum windows warm.

**Details**: The teleport gate moves to bearing 34, across the pad.

**Status:** Built in M5 (`game/cozy/bazaar.py`), waiting for the owner. 17,824 triangles; the stem is longer than first drawn so the star shows over the dome from the pad

## ASSET-008: Four small shop fronts

| Field | Value |
|---|---|
| Planet | [Bazaar](../../art/planets/bazaar.md) |
| Category | 3D, built in code |
| Milestone | M5 |
| Size | 5 to 6 m high, 6 to 7 m wide each |
| Door | Open front, 2.4 m or wider |
| Triangles | up to 2,500 each |
| Textures | no new images; existing covers and generated text cards are allowed |

**Shape**: Hangar: wide round arch with a ship showing. Paint workshop: shelf of jars under an awning. Furniture boutique: tiled roof and one armchair. Trail stall: three tall glass tubes.

**Materials**: Clay, wood, awnings in brick `#c4503e` and cream.

**Light**: One lamp colour each: white, rose, amber, violet.

**Details**: Two on each side of the square, clear of the gate, the pad and the 4 m path; exact places and how they open into the shop are decided in the M5 level design. Prices and items do not change.

**Status:** Built in M5 (`game/cozy/bazaar.py`), waiting for the owner. Bearings 290, 334, 138 and 94, 11 m from the pad; each opens into its own part of the Star Shop. Hangar 2,328, furniture 3,236, paints 3,188, trails 3,484 triangles: three are over the proposed 2,500

## ASSET-009: Giant old tree

| Field | Value |
|---|---|
| Planet | [Hearth](../../art/planets/hearth.md) |
| Category | 3D, built in code |
| Milestone | M7 |
| Size | 22 m high, crown 24 m wide, trunk 4 m across |
| Door | No door; the cabin keeps its own |
| Triangles | up to 25,000 |
| Textures | no new images; existing covers and generated text cards are allowed |

**Shape**: Leaning trunk with a twist, five great roots, four main limbs, seven to nine large crown clumps with sky showing between them.

**Materials**: Warm bark, green `#386b42` with sunlit olive tops.

**Light**: Unlit; sun through the crown edge.

**Details**: Stands 18 m from the pad at bearing about 240, past the campfire. The ground there is dry and nearly level, and neither moon is behind it.

**Status:** Built in M7 (`game/cozy/homestead.py`, `game/cozy/fourworlds.py`), waiting for the owner

## ASSET-010: Teapot Tea House

| Field | Value |
|---|---|
| Planet | [Kettle](../../art/planets/kettle.md) |
| Category | 3D, built in code |
| Milestone | M7 |
| Size | 13 m high, 20 m from spout to handle; front no more than 7 m toward the pad, door at most 5.9 m |
| Door | Round-topped door, 2.6 m wide, 3.4 m high |
| Triangles | up to 25,000 |
| Textures | no new images; existing covers and generated text cards are allowed |

**Shape**: Wide round belly, curved spout, looped handle, domed lid with a round knob. Two round windows. Stone foot with moss.

**Materials**: Glazed clay in cream `#efe0c2` and orange `#d0743a` with one painted band.

**Light**: Light under the lid and in the windows.

**Details**: Slow steam from the spout, away from the path.

**Status:** Built in M7 (`game/cozy/homestead.py`, `game/cozy/fourworlds.py`), waiting for the owner

## ASSET-011: Clockwork Observatory and cube

| Field | Value |
|---|---|
| Planet | [Tessera](../../art/planets/tessera.md) |
| Category | 3D, built in code |
| Milestone | M7 |
| Size | Drum and dome 10 m wide and 14 m high on a stepped base 15 m wide; cube edge 4.5 m, from 16.2 to 24 m; tilted ring 16 m across and 0.8 m thick, standing about 3 m clear on each side; front no more than 7 m toward the pad, door at most 5.6 m |
| Door | Round door in a gear frame, 2.8 m wide, 3.2 m high |
| Triangles | up to 25,000 |
| Textures | no new images; existing covers and generated text cards are allowed |

**Shape**: Tall narrow drum of cut slabs, domed roof with one open slit, one large tilted brass ring around it. The cube is made of six to eight interlocking slabs of unequal size, like a wooden puzzle. It stands on its corner above the slit and turns once a minute.

**Materials**: Teal slabs with pale edges, brass `#c8a04a`, cream `#efe0c2`.

**Light**: Pale gold seams, a thin beam from slit to cube.

**Details**: No three-by-three grid and no many-coloured faces: it must not look like the famous puzzle toy.

**Status:** Built in M7 (`game/cozy/homestead.py`, `game/cozy/fourworlds.py`), waiting for the owner

## ASSET-012: Stepped tower

| Field | Value |
|---|---|
| Planet | [Skyhop](../../art/planets/skyhop.md) |
| Category | 3D, built in code |
| Milestone | M7 |
| Size | 24 m high, 19 m across at the base; front no more than 7 m toward the pad |
| Door | Door in the lowest block, 2.6 m wide, 3.4 m high, at most 6.2 m from the centre |
| Triangles | up to 25,000 |
| Textures | no new images; existing covers and generated text cards are allowed |

**Shape**: Seven rounded blocks, each smaller and turned from the last, with thick grass lips. The upper three float with small gaps. A brass wind vane with cloth streamers on the top.

**Materials**: Rock `#706e7a` mixed with sand, grass `#8cba6c`.

**Light**: Sunlight; one gold lamp at the door.

**Details**: Small paper kites and wind bells mark the way up. No coins or flag outside.

**Status:** Built in M7 (`game/cozy/homestead.py`, `game/cozy/fourworlds.py`), waiting for the owner
