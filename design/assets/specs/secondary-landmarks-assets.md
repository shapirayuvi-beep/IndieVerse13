# Asset Specs: secondary landmarks and story spots

> **Source**: `game/cozy/landmarks.py` (PLAN)
> **Art Bible**: `design/art/art-bible.md` §21 (scale 21.4, shape 21.5, materials 21.6, light 21.7, text 21.8)
> **Generated**: 2026-12-23
> **Status**: 21 assets specced / 0 approved / Bazaar's mesas and windmill built in M5, the rest in M7 (`game/cozy/homestead.py`) / 0 done

Everything is built in code from the game's own shape kit, so the framework's image-generation prompts are left out. Triangle limits are
proposals until M2 measures their real cost.

These support the signature landmark and stay under two thirds of its height, so several get smaller than today. On Tessera the height that
counts is the top of the cube. Together they stay under 12,000 triangles per planet.

| ID | Name | Planets | Height today, m | New height, m | Shape | Milestone |
|---|---|---|---|---|---|---|
| ASSET-013 | Rock spires | Ironpeak | 18 | 14 | Lean 10 to 20 degrees; three joined at the base | M3 |
| ASSET-014 | Rock arch | Ironpeak, Bloomfall, Skyhop | 13 to 15 | 12 (Bloomfall 9) | One smooth worn span, thicker at one foot; flowers on Bloomfall, grass on Skyhop | M3, M7 |
| ASSET-015 | Ruined tower | Lumen, Ironpeak, Hollowmoon | 13 to 15 | 10 | Broken crown, fallen blocks, soft worn edges; green lamp only on Hollowmoon | M3, M4 |
| ASSET-016 | Dead tree | Hollowmoon | 18 | 10 | Twisted trunk, two bare limbs reaching away from the skull | M3 |
| ASSET-017 | Blossom tree | Bloomfall | 18 | 7.5 | Bent trunk, five pink clumps lighter than the lotus | M3 |
| ASSET-018 | Stone circle | Hearth, Hollowmoon, Bloomfall | 8 to 10 | 4 | Seven or more uneven stones, one fallen | M3, M7 |
| ASSET-019 | Mesas | Bazaar | 10 to 13 | 8 to 11 | Layered bands, rounded rims, sand piled at the foot | M5 |
| ASSET-020 | Windmill | Bazaar, Kettle | 15 to 16 | 8 | Tapered body, cloth sails, slow turn; different roof on each world | M5, M7 |
| ASSET-021 | Giant mushrooms | Kettle | 12 | 8 | Three heights, soft gills below | M7 |
| ASSET-022 | Stacked stones | Kettle, Tessera | 8 to 10 | 5 | Five to seven rounded stones, slightly off balance | M7 |
| ASSET-023 | Floating slab ring | Tessera | 15 | 12 | Eight clean slabs with gold seams, far from the observatory | M7 |
| ASSET-024 | Grass pillars | Skyhop | 17 | 14 | Rounded pillars with one grass cap each | M7 |
| ASSET-025 | Cave | Hearth, Lumen, Ironpeak, Kettle, Skyhop | 4 to 4.4 | 4 to 4.5 | Smooth mouth with a lip, dark inside, one accent light in the planet colour. Lumen's Hidden Gems cave in the village is a separate model and follows the same rules | M3, M4, M7 |
| ASSET-026 | Old camp | Hearth, Bazaar, Ironpeak, Bloomfall, Kettle | 1 (story size) | same | Tent with real folds, cold fire ring, one lantern | with its planet |
| ASSET-027 | Old probe | Hearth, Lumen, Bazaar, Hollowmoon, Tessera, Skyhop | 1 (story size) | same | Bent dish, scratched metal, one slow red light | with its planet |
| ASSET-028 | Signpost | Hearth, Lumen, Hollowmoon, Bloomfall, Kettle, Skyhop | 1 (story size) | same | Three arms, worn wood, no words | with its planet |
| ASSET-029 | Taste Telescope | Lumen | about 2 | 3 | Brass tube on a wooden tripod, on a small stone step | M4 |
| ASSET-030 | Mystery Comet beacon | Lumen | about 2 | 3 | Small stone stand with a comet of violet glass and a curved tail. Moves to bearing 34, the place the sword leaves free; its walk-up point moves with it | M4 |
| ASSET-031 | Cabin | Hearth | about 5 | 5 | Log walls, stone base, thick roof with deep overhang, one lit window, chimney | M7 |
| ASSET-032 | Crystal | Tessera | 11 | 6 | One clean cluster, pale gold inside | M7 |
| ASSET-033 | Friendly creature | Hollowmoon | new | 1.2 | Round body in moss-grey fur `#6b7560` with a paler belly, amber eyes, wide grin with blunt teeth, short rounded paws. Never blue, no long arms, no sharp teeth. Peeks from behind a grave and does not move | M3 |
