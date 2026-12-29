# What becomes of the old models

1218 models: **733 keep**, **359 rebuild**, **84 simplify**, **42 proportions**. Each one stands in `models.csv`. Written by `tools/model_table.py`.

This is a plan made from what each model was made for and from its triangles. **Not every model was looked at.** The phase that needs one looks at it from the new camera first and may decide otherwise.

| Made by | Models | Largest, middle step | Becomes | Already in the new game | Why |
|---|---|---|---|---|---|
| bazaar_fronts | 4 | 13,272 | 3 simplify, 1 keep |  | more than 4000 triangles at the middle step; reads well from above |
| bazaar_things | 11 | 4,244 | 10 keep, 1 simplify |  | more than 4000 triangles at the middle step; reads well from above |
| belt_things | 8 | 1,920 | 8 keep |  | reads well from above |
| bloom_arch | 1 | 16,720 | 1 simplify |  | more than 4000 triangles at the middle step |
| bloom_lotus | 1 | 5,440 | 1 simplify |  | more than 4000 triangles at the middle step |
| bloom_things | 7 | 2,668 | 7 keep |  | reads well from above |
| bounce_things | 29 | 1,616 | 29 keep |  | reads well from above |
| bounce_walls | 32 | 1,160 | 32 rebuild |  | pieces of tall house fronts for walking between them; from above we need low fronts and thick roofs |
| camp_props | 7 | 2,436 | 7 keep | 5 | reads well from above |
| duel_things | 6 | 3,974 | 6 keep |  | reads well from above |
| fair_things | 8 | 2,876 | 8 keep |  | reads well from above |
| folk_astra | 1 | 2,671 | 1 proportions |  | larger head, shorter legs, new movements (bring_art.py does it) |
| folk_beast | 4 | 1,370 | 4 keep |  | animals and things in the hand |
| folk_cat | 3 | 1,222 | 3 keep | 1 | animals and things in the hand |
| folk_cloak | 4 | 2,076 | 4 proportions |  | larger head, shorter legs, new movements (bring_art.py does it) |
| folk_critter | 4 | 2,704 | 4 proportions | 3 | larger head, shorter legs, new movements (bring_art.py does it) |
| folk_cube | 1 | 1,798 | 1 keep |  | animals and things in the hand |
| folk_deer | 3 | 1,488 | 3 keep |  | animals and things in the hand |
| folk_flock | 1 | 356 | 1 keep |  | animals and things in the hand |
| folk_ghost | 4 | 462 | 4 proportions |  | larger head, shorter legs, new movements (bring_art.py does it) |
| folk_horse | 3 | 3,184 | 3 keep |  | animals and things in the hand |
| folk_jelly | 4 | 300 | 4 proportions |  | larger head, shorter legs, new movements (bring_art.py does it) |
| folk_kettle | 8 | 2,330 | 8 proportions |  | larger head, shorter legs, new movements (bring_art.py does it) |
| folk_knight | 8 | 2,712 | 8 proportions |  | larger head, shorter legs, new movements (bring_art.py does it) |
| folk_pigeon | 2 | 1,268 | 2 keep |  | animals and things in the hand |
| folk_rabbit | 2 | 954 | 2 keep | 1 | animals and things in the hand |
| folk_robot | 4 | 2,318 | 4 proportions |  | larger head, shorter legs, new movements (bring_art.py does it) |
| folk_sheep | 3 | 1,642 | 3 keep |  | animals and things in the hand |
| folk_things | 19 | 442 | 19 keep | 2 | animals and things in the hand |
| folk_traveller | 4 | 2,671 | 4 proportions | 2 | larger head, shorter legs, new movements (bring_art.py does it) |
| frontier_things | 24 | 3,108 | 24 keep | 1 | reads well from above |
| frontier_walls | 30 | 2,162 | 30 rebuild |  | pieces of tall house fronts for walking between them; from above we need low fronts and thick roofs |
| great_tree | 1 | 5,200 | 1 rebuild |  | rounder and shorter trees with leaf cards |
| great_tree_bits | 1 | 3,200 | 1 rebuild |  | rounder and shorter trees with leaf cards |
| hall_arena | 10 | 5,558 | 10 rebuild |  | shells of large rooms seen from inside; the new rooms have an open front |
| hall_clock | 10 | 16,192 | 10 rebuild |  | shells of large rooms seen from inside; the new rooms have an open front |
| hall_clock_things | 21 | 6,960 | 19 keep, 2 simplify |  | more than 4000 triangles at the middle step; reads well from above |
| hall_common | 9 | 4,100 | 9 rebuild |  | shells of large rooms seen from inside; the new rooms have an open front |
| hall_crowd | 8 | 832 | 8 keep |  | reads well from above |
| hall_lodge | 12 | 9,044 | 12 rebuild |  | shells of large rooms seen from inside; the new rooms have an open front |
| hall_manor | 12 | 9,710 | 12 rebuild |  | shells of large rooms seen from inside; the new rooms have an open front |
| hall_manor_things | 15 | 5,741 | 10 keep, 5 simplify |  | more than 4000 triangles at the middle step; reads well from above |
| hall_shop | 21 | 4,778 | 21 rebuild |  | shells of large rooms seen from inside; the new rooms have an open front |
| hall_shop_things | 17 | 11,450 | 14 keep, 3 simplify |  | more than 4000 triangles at the middle step; reads well from above |
| hall_sky | 20 | 8,776 | 20 rebuild |  | shells of large rooms seen from inside; the new rooms have an open front |
| hall_tea | 10 | 6,770 | 10 rebuild |  | shells of large rooms seen from inside; the new rooms have an open front |
| hall_tea_things | 20 | 9,744 | 15 keep, 5 simplify |  | more than 4000 triangles at the middle step; reads well from above |
| hall_vale | 9 | 4,050 | 9 rebuild |  | shells of large rooms seen from inside; the new rooms have an open front |
| hearth_cabin | 2 | 9,500 | 2 simplify | 2 | more than 4000 triangles at the middle step |
| hearth_campfire | 1 | 4,000 | 1 keep | 1 | reads well from above |
| hearth_caves | 2 | 4,500 | 1 simplify, 1 keep |  | more than 4000 triangles at the middle step; reads well from above |
| hearth_ground | 1 | 2 | 1 rebuild |  | ground and sheets are made anew by the map |
| hearth_pad | 1 | 6,500 | 1 simplify | 1 | more than 4000 triangles at the middle step |
| hearth_rocks | 5 | 1,950 | 5 keep | 5 | reads well from above |
| hearth_tree | 11 | 500 | 11 rebuild |  | rounder and shorter trees with leaf cards |
| hearth_wild | 6 | 210 | 6 keep | 2 | reads well from above |
| hollow_district | 31 | 6,272 | 30 keep, 1 simplify |  | more than 4000 triangles at the middle step; reads well from above |
| hollow_district_great | 4 | 8,954 | 1 keep, 3 simplify |  | more than 4000 triangles at the middle step; reads well from above |
| hollow_great | 8 | 3,154 | 8 keep |  | reads well from above |
| hollow_lanes | 23 | 2,704 | 23 keep |  | reads well from above |
| hollow_rooms | 43 | 13,798 | 41 keep, 2 simplify |  | more than 4000 triangles at the middle step; reads well from above |
| hollow_skull | 1 | 16,445 | 1 simplify |  | more than 4000 triangles at the middle step |
| hollow_things | 9 | 4,314 | 1 simplify, 8 keep |  | more than 4000 triangles at the middle step; reads well from above |
| hollow_walls | 39 | 1,423 | 39 rebuild |  | pieces of tall house fronts for walking between them; from above we need low fronts and thick roofs |
| home_board | 6 | 4,240 | 5 keep, 1 simplify |  | more than 4000 triangles at the middle step; reads well from above |
| home_hearth | 1 | 14,000 | 1 simplify |  | more than 4000 triangles at the middle step |
| home_lounge | 6 | 9,944 | 2 simplify, 4 keep |  | more than 4000 triangles at the middle step; reads well from above |
| home_nook | 11 | 9,176 | 7 keep, 4 simplify |  | more than 4000 triangles at the middle step; reads well from above |
| home_rugs | 5 | 2,006 | 5 keep |  | reads well from above |
| home_shelves | 14 | 6,136 | 13 keep, 1 simplify |  | more than 4000 triangles at the middle step; reads well from above |
| home_timber | 7 | 2,980 | 7 rebuild |  | shells of large rooms seen from inside; the new rooms have an open front |
| home_walls | 5 | 6,255 | 5 rebuild |  | shells of large rooms seen from inside; the new rooms have an open front |
| iron_great | 6 | 3,536 | 6 keep |  | reads well from above |
| iron_sword | 1 | 18,375 | 1 simplify |  | more than 4000 triangles at the middle step |
| iron_things | 10 | 2,414 | 10 keep |  | reads well from above |
| iron_walls | 31 | 1,576 | 31 rebuild |  | pieces of tall house fronts for walking between them; from above we need low fronts and thick roofs |
| iron_yards | 19 | 2,208 | 19 keep |  | reads well from above |
| keepsakes | 14 | 1,452 | 14 keep |  | reads well from above |
| kettle_districts | 17 | 7,936 | 13 keep, 4 simplify | 1 | more than 4000 triangles at the middle step; reads well from above |
| kettle_fountain | 1 | 11,470 | 1 simplify |  | more than 4000 triangles at the middle step |
| kettle_ground | 7 | 378 | 7 rebuild |  | ground and sheets are made anew by the map |
| kettle_pot | 1 | 26,268 | 1 simplify |  | more than 4000 triangles at the middle step |
| kettle_rooms | 36 | 2,246 | 36 keep |  | reads well from above |
| kettle_shelves | 10 | 5,446 | 9 keep, 1 simplify |  | more than 4000 triangles at the middle step; reads well from above |
| kettle_street | 28 | 5,677 | 26 keep, 2 simplify | 2 | more than 4000 triangles at the middle step; reads well from above |
| kettle_things | 13 | 7,132 | 10 keep, 3 simplify | 2 | more than 4000 triangles at the middle step; reads well from above |
| kettle_walls | 38 | 1,480 | 38 rebuild |  | pieces of tall house fronts for walking between them; from above we need low fronts and thick roofs |
| kettle_wares | 23 | 1,512 | 23 keep |  | reads well from above |
| leaf_sheet | 1 | 2 | 1 rebuild | 1 | ground and sheets are made anew by the map |
| letter_things | 5 | 1,368 | 5 keep |  | reads well from above |
| library_nook | 1 | 8,999 | 1 simplify |  | more than 4000 triangles at the middle step |
| lumen_arena | 4 | 11,204 | 3 simplify, 1 keep |  | more than 4000 triangles at the middle step; reads well from above |
| lumen_crown | 1 | 7,412 | 1 simplify |  | more than 4000 triangles at the middle step |
| lumen_play | 4 | 5,046 | 1 simplify, 3 keep |  | more than 4000 triangles at the middle step; reads well from above |
| lumen_things | 10 | 3,792 | 10 keep |  | reads well from above |
| old_stones | 3 | 900 | 3 keep |  | reads well from above |
| old_things | 5 | 7,530 | 3 keep, 2 simplify |  | more than 4000 triangles at the middle step; reads well from above |
| prism_district | 34 | 2,406 | 34 keep |  | reads well from above |
| prism_district_great | 10 | 6,680 | 7 keep, 3 simplify |  | more than 4000 triangles at the middle step; reads well from above |
| prism_rooms | 62 | 3,124 | 62 keep |  | reads well from above |
| prism_things | 29 | 2,436 | 29 keep |  | reads well from above |
| prism_walls | 32 | 988 | 32 rebuild |  | pieces of tall house fronts for walking between them; from above we need low fronts and thick roofs |
| range_things | 5 | 3,260 | 5 rebuild |  | made for hands in front of the eyes |
| ship_acorn | 1 | 3,356 | 1 keep | 1 | reads well from above |
| ship_bumble | 1 | 9,504 | 1 simplify |  | more than 4000 triangles at the middle step |
| ship_lantern | 1 | 11,756 | 1 simplify |  | more than 4000 triangles at the middle step |
| ship_manta | 1 | 8,892 | 1 simplify |  | more than 4000 triangles at the middle step |
| ship_needle | 1 | 4,960 | 1 simplify |  | more than 4000 triangles at the middle step |
| ship_prism | 1 | 4,116 | 1 simplify |  | more than 4000 triangles at the middle step |
| ship_saucer | 1 | 4,058 | 1 simplify |  | more than 4000 triangles at the middle step |
| ship_teapot | 1 | 7,630 | 1 simplify |  | more than 4000 triangles at the middle step |
| ship_whale | 1 | 7,680 | 1 simplify |  | more than 4000 triangles at the middle step |
| shop_big | 4 | 7,658 | 2 simplify, 2 keep |  | more than 4000 triangles at the middle step; reads well from above |
| shop_small | 6 | 8,696 | 3 simplify, 3 keep |  | more than 4000 triangles at the middle step; reads well from above |
| sky_things | 10 | 1,754 | 10 keep |  | reads well from above |
| sky_tower | 1 | 21,358 | 1 simplify |  | more than 4000 triangles at the middle step |
| star_shop | 1 | 27,584 | 1 simplify |  | more than 4000 triangles at the middle step |
| tess_dome | 1 | 22,110 | 1 simplify |  | more than 4000 triangles at the middle step |
| tess_things | 13 | 908 | 13 keep |  | reads well from above |
| travel_gate | 1 | 7,000 | 1 simplify |  | more than 4000 triangles at the middle step |
| traveller | 1 | 8,932 | 1 proportions | 1 | larger head, shorter legs, new movements (bring_art.py does it) |
| village_signs | 12 | 2,638 | 12 keep | 4 | reads well from above |
| wild_sheet | 1 | 2 | 1 rebuild | 1 | ground and sheets are made anew by the map |
| wish_stall | 1 | 9,000 | 1 simplify |  | more than 4000 triangles at the middle step |
| world_things | 4 | 3,752 | 4 keep |  | reads well from above |
