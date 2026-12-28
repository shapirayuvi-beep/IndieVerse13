"""All the worlds but Hearth in the new look (stages R4 and R5; Lumen's own places are in lumen_art.py): the great landmark of each world, what stands round it, and the ground, stones and plants of the world.
The models are built by art/worlds/*.py. The landmark's frame is the one of signature.py: x right, y away from the visitor, z up, the front faces -y; every distance to a
door is the same as there, so nothing in the play changes. If a model is missing the world keeps its old shapes."""
import math
import numpy as np
from . import assets3d, hearth_art, look, signature

FAMILY = {'hollowmoon': ('hollow_skull', 'hollow_door', 'hollow_sign', 'hollow_grave_a', 'hollow_grave_b', 'hollow_grave_c', 'hollow_fence', 'hollow_lamp', 'hollow_tree', 'hollow_friend'),
          'ironpeak': ('iron_sword', 'iron_door', 'iron_brazier', 'iron_banner_a', 'iron_banner_b', 'iron_rack', 'iron_post', 'iron_seat', 'iron_columns', 'iron_rock_a', 'iron_rock_b', 'hollow_tree'),
          'bloomfall': ('bloom_lotus', 'bloom_arch', 'bloom_stone_a', 'bloom_stone_b', 'bloom_stone_c', 'bloom_reeds', 'bloom_pad_a', 'bloom_pad_b', 'bloom_sign'),
          'kettle': ('kettle_pot', 'kettle_house', 'kettle_house_b', 'kettle_mill', 'kettle_sails', 'kettle_shroom', 'stone_pile', 'kettle_pumpkin', 'kettle_pumpkin_b', 'kettle_wheat', 'kettle_cup', 'kettle_hive', 'kettle_barrow', 'kettle_line', 'hearth_pine', 'hearth_pine_b', 'hearth_pine_c', 'prop_bench'),
          'tessera': ('tess_dome', 'tess_stele', 'tess_stele_b', 'tess_block', 'tess_slab', 'tess_gear', 'tess_bulbs', 'stone_pile') + tuple(f'tess_cube_{i}' for i in range(7)),
          'skyhop': ('sky_tower', 'sky_pillar_a', 'sky_pillar_b', 'sky_isle_a', 'sky_isle_b', 'sky_isle_c', 'sky_vane', 'sky_sock', 'sky_kite', 'sky_fence', 'sky_frame', 'hearth_pine', 'hearth_pine_b', 'hearth_pine_c', 'bloom_reeds'),
          'bazaar': ('star_shop', 'front_hangar', 'front_paints', 'front_cabin', 'front_trails', 'cactus_a', 'cactus_b', 'cactus_c', 'bazaar_mesa', 'sand_rock', 'sand_rock_b', 'market_tent', 'market_well', 'market_sail', 'market_rug', 'thorn_bush', 'kettle_mill',
                     'kettle_sails', 'hearth_lamp', 'prop_crate', 'prop_barrel', 'prop_sacks'),
          'lumen': ('lumen_crown', 'lumen_crystal_a', 'lumen_crystal_b', 'lumen_crystal_c', 'lumen_slate_a', 'lumen_slate_b', 'lumen_bulbs', 'lumen_moss', 'lumen_geode', 'lumen_telescope', 'lumen_beacon', 'match_sword', 'match_card', 'match_pass', 'match_wish',
                    'match_arena', 'match_stage', 'match_post', 'lumen_catalog')}
SHARED = ('hearth_pad', 'hearth_rock', 'hearth_rock_b', 'hearth_rock_c', 'hearth_rock_d', 'hearth_tree', 'hearth_tree_b', 'hearth_tree_c', 'hearth_tree_d', 'hearth_young', 'hearth_young_b', 'hearth_young_c', 'hearth_bush', 'hearth_bush_b',
          'hearth_fern', 'hearth_fern_b', 'prop_toadstools', 'game_stand', 'games_gate', 'ruin_tower', 'rock_arch', 'great_tree', 'old_stone', 'old_stone_b', 'old_stone_c')
ROCKS = ('hearth_rock', 'hearth_rock_b', 'hearth_rock_c', 'hearth_rock_d')
PINES = ('hearth_pine', 'hearth_pine_b', 'hearth_pine_c')
AUTUMN = ((2.3, 0.98, 0.62), (2.35, 1.42, 0.75), (1.95, 0.66, 0.66), (1.7, 1.25, 0.72))
TREES = ('hearth_tree', 'hearth_tree_b', 'hearth_tree_c', 'hearth_tree_d')
# what stands in for each old plant or stone: (models, size, metres a walker is kept away, colour of the whole, colour of the leaves alone)
KINDS = {
    'hollowmoon': {'dead_tree': (('hollow_tree',), 0.95, 0.45, None, None), 'grave': (('hollow_grave_a', 'hollow_grave_b', 'hollow_grave_c'), 0.95, 0.4, None, None), 'rock_group': (ROCKS, 1.0, 1.1, (0.86, 0.98, 0.94), None),
                   'mushroom': (('prop_toadstools',), 1.2, 0.0, (0.80, 0.95, 0.80), None), 'bulb_plant': (('hearth_fern', 'hearth_fern_b'), 1.2, 0.0, (0.62, 0.78, 0.74), None)},
    'ironpeak': {'rock_group': (('iron_rock_a', 'iron_columns', 'iron_rock_b'), 1.0, 1.0, None, None), 'rock': (('iron_rock_b', 'iron_rock_a'), 0.55, 0.5, None, None), 'banner': (('iron_banner_a', 'iron_banner_b'), 0.72, 0.2, None, None),
                 'sword_ground': (('iron_post', 'iron_rack', 'iron_rock_a'), 0.95, 0.5, None, None), 'dead_tree': (('hollow_tree',), 0.72, 0.4, (1.35, 1.0, 0.82), None)},
    'bloomfall': {'blossom': (TREES, 0.86, 0.4, None, (2.35, 1.12, 2.7)), 'broadleaf': (TREES, 0.86, 0.4, None, None), 'willow': (('hearth_young', 'hearth_young_b', 'hearth_young_c'), 1.25, 0.25, None, None), 'bush': (('hearth_bush', 'hearth_bush_b'), 1.0, 0.0, None, None),
                  'rock_group': (('bloom_stone_c', 'bloom_stone_a', 'bloom_stone_b'), 1.35, 1.0, None, None), 'lotus': (('hearth_fern', 'hearth_fern_b'), 1.15, 0.0, None, None), 'reeds': (('bloom_reeds',), 0.9, 0.0, None, None), 'mushroom': (('prop_toadstools',), 1.1, 0.0, None, None)},
    'kettle': {'broadleaf': (TREES, 0.84, 0.4, None, AUTUMN), 'pine': (PINES, 0.85, 0.35, None, None), 'house': (('kettle_house', 'kettle_house_b'), 1.0, 1.9, None, None), 'wheat': (('kettle_wheat',), 1.0, 0.0, None, None),
               'bush': (('hearth_bush', 'hearth_bush_b'), 1.0, 0.0, None, AUTUMN), 'rock_group': (ROCKS, 1.0, 1.1, (1.12, 0.98, 0.84), None), 'rock': (('kettle_pumpkin', 'kettle_pumpkin_b'), 0.95, 0.0, None, None)},
    'tessera': {'cube': (('tess_block',), 1.9, 0.9, None, None), 'monolith': (('tess_stele', 'tess_stele_b'), 1.0, 0.5, None, None), 'crystal': (('tess_block', 'tess_gear', 'tess_stele_b'), 0.9, 0.6, None, None), 'bulb_plant': (('tess_bulbs',), 1.0, 0.0, None, None),
                'shrub': (('hearth_bush_b', 'hearth_bush'), 1.0, 0.0, None, (0.62, 1.05, 1.15)), 'rock_group': (ROCKS, 0.9, 1.0, (0.72, 1.0, 1.0), None)},
    'skyhop': {'lollipop': (TREES, 0.80, 0.4, None, (0.92, 1.18, 0.80)), 'pine': (PINES, 0.95, 0.35, None, None), 'bush': (('hearth_bush', 'hearth_bush_b'), 1.0, 0.0, None, None), 'rock_group': (('hearth_rock', 'hearth_rock_b', 'sky_pillar_b'), 1.0, 1.0, (1.22, 1.08, 0.98), None),
               'rock': (ROCKS, 0.6, 0.5, (1.22, 1.08, 0.98), None), 'reeds': (('bloom_reeds',), 0.9, 0.0, None, None)},
    'bazaar': {'cactus': (('cactus_a', 'cactus_b', 'cactus_c'), 1.0, 0.45, None, None), 'rock_group': (('sand_rock', 'sand_rock_b'), 1.0, 1.1, None, None), 'rock': (('sand_rock_b', 'sand_rock'), 0.55, 0.5, None, None), 'tent': (('market_tent',), 1.1, 1.8, None, None),
               'bush': (('thorn_bush',), 1.3, 0.0, None, None)},
    'lumen': {'crystal': (('lumen_crystal_a', 'lumen_crystal_b', 'lumen_crystal_c'), 1.0, 0.7, None, None), 'bulb_plant': (('lumen_bulbs',), 1.05, 0.0, None, None), 'mound': (('lumen_moss',), 1.0, 0.0, None, None),
              'rock_group': (('lumen_slate_a', 'lumen_slate_b'), 1.1, 1.0, None, None), 'rock': (('lumen_slate_b',), 0.7, 0.5, None, None)}}
# the ground: which image lies on the open land, then for land, bare earth and rock (red, green, blue, how much of the image's own colour is taken out)
LAND = {'hollowmoon': ('grass', (0.62, 0.74, 0.70, 0.55), (0.66, 0.72, 0.74, 0.6), (0.74, 0.86, 0.84, 0.5)),
        'ironpeak': ('soil', (1.42, 0.80, 0.56, 0.45), (1.75, 1.08, 0.74, 0.5), (1.62, 0.84, 0.62, 0.7)),
        'bloomfall': ('grass', (0.80, 0.88, 0.80, 0.0), (1.12, 0.98, 0.88, 0.1), (1.12, 1.0, 0.92, 0.3)),
        'kettle': ('grass', (1.12, 0.88, 0.66, 0.35), (1.0, 0.80, 0.62, 0.25), (1.20, 0.92, 0.74, 0.3)), 'tessera': ('grass', (0.40, 0.70, 0.76, 0.75), (0.66, 0.86, 0.86, 0.7), (0.66, 1.0, 1.02, 0.7)),
        'skyhop': ('grass', (0.90, 0.94, 0.84, 0.22), (1.15, 1.02, 0.90, 0.2), (1.35, 1.15, 1.02, 0.4)), 'bazaar': ('soil', (2.30, 1.75, 1.18, 0.6), (1.95, 1.42, 0.95, 0.5), (1.65, 1.10, 0.76, 0.6)),
        'lumen': ('soil', (0.92, 0.84, 1.28, 0.9), (1.06, 0.98, 1.28, 0.9), (0.72, 0.66, 1.05, 0.9))}
# blades of grass: how many tufts, and four colours from hollow to rise
GRASS = {'hollowmoon': (9000, ((0.17, 0.23, 0.19), (0.24, 0.30, 0.24), (0.33, 0.37, 0.29), (0.44, 0.45, 0.34))), 'bloomfall': (13000, ((0.22, 0.35, 0.15), (0.30, 0.44, 0.20), (0.40, 0.53, 0.26), (0.55, 0.60, 0.34))),
         'kettle': (11000, ((0.36, 0.30, 0.12), (0.48, 0.38, 0.15), (0.60, 0.46, 0.19), (0.72, 0.56, 0.27))), 'skyhop': (13000, ((0.24, 0.40, 0.15), (0.32, 0.50, 0.19), (0.42, 0.58, 0.25), (0.56, 0.66, 0.33))),
         'tessera': (5000, ((0.12, 0.27, 0.27), (0.18, 0.36, 0.34), (0.26, 0.45, 0.41), (0.40, 0.54, 0.46)))}


def ready(p):
    """may this planet use the new look?"""
    return p.id in FAMILY and assets3d.on() and all(assets3d.load(n) is not None for n in FAMILY[p.id] + SHARED)


def plant(p, kind, d, M, s):
    """one tree, grave or rock in place of an old one; True if this kind has a new shape"""
    if kind not in KINDS[p.id]:
        return False
    names, k, r, whole, leaf = KINDS[p.id][kind]; i = int(abs(d @ (917.0, 523.0, 311.0)) * 10); name = names[i % len(names)]
    sink = 0.0
    if r and ('tree' in name or 'young' in name or name == 'iron_columns'):
        h = p.terrain.height(d); sink = min(1.0, max(h - p.terrain.height(hearth_art._local(p, d, M, x, y)) for x, y in ((1.3, 0), (-1.3, 0), (0, 1.3), (0, -1.3))) * s * 0.8)
    n = hearth_art._put(p, name, d * (p.terrain.height(d) - max(0.0, sink) - (0.16 * s if 'rock' in name or 'stone' in name else 0.04)), M, s * k, r * s)
    t = 0.90 + 0.18 * ((i * 0.37) % 1.0)                                        # no two of a kind quite the same
    if whole:
        n.setColorScale(whole[0] * t, whole[1] * t, whole[2] * t, 1)
    if leaf and isinstance(leaf[0], tuple):
        leaf = leaf[(i // 3) % len(leaf)]
    if leaf:
        for q in n.findAllMatches('**/leaf*'):
            q.setColorScale(leaf[0] * t, leaf[1] * (2 - t), leaf[2], 1)
    return True


def landmark(w, p, k, key):
    """the landmark that is the door of its world, with what stands round it; returns the door's distance, as signature.py does"""
    d = np.asarray(k.o) / np.linalg.norm(k.o); o, M = np.asarray(k.o), np.asarray(k.M); rad = math.degrees

    def at(x, y, z=0.0):
        return o + M @ np.array([x, y, signature.ground(k, x, y) + z])

    def stand(name, x, y, turn=0.0, solid=0.0, scale=1.0, sink=0.03):
        n = hearth_art._stand(w, p, name, d, M, x, y, turn, solid, sink, scale); tag = [float(v) for v in assets3d.load(name).getTag('lamps').split()]
        if tag:
            c = n.getMat().xformPoint(tuple(tag[:3])); hearth_art._lamp(p, np.array([c.x, c.y, c.z]), np.eye(3), (0, 0, 0), 0.0, 0.7)
        return n

    def walls(*circles):
        for x, y, r in circles:
            hearth_art.block(p, at(x, y), r)
    p.landmark_top = signature.TOP[key]
    if key in GREAT:
        return GREAT[key](p, k, at, stand, walls)
    if key == 'horror':
        _grain(hearth_art._put(p, 'hollow_skull', o, M)); hearth_art._put(p, 'hollow_door', at(0, -3.2, -0.02), M); walls((0, 3.4, 6.0), (-5.6, -2.9, 1.5), (5.6, -2.9, 1.5), (-2.9, -3.0, 0.8), (2.9, -3.0, 0.8))
        for s in (-1, 1):
            hearth_art._glow(p, _v(o + M @ np.array([s * 2.62, -3.5, 7.0])), 1.9, 0.30, (0.62, 0.92, 0.55))
        hearth_art._lamp(p, at(0, -4.2, 2.7), np.eye(3), (0, 0, 0), 1.2, 0.0)
        stand('hollow_sign', -8.6, -6.1, rad(-0.5), 0.0); walls((-10.0, -5.3, 0.3), (-7.1, -6.9, 0.3))
        for i, (x, y, a, z) in enumerate(((8.6, -5.4, 0.3, 1.15), (10.4, -3.0, -0.3, 1.0), (-10.8, -2.2, 0.2, 1.05), (-9.6, 2.8, 0.5, 1.0), (10.8, 1.0, -0.5, 0.95))):
            stand('hollow_grave_' + 'abcab'[i], x, y, rad(a), 0.45, z)
        stand('hollow_friend', 9.75, -4.75, 24, 0.6, 1.0)
        for x, y, a in ((-11.6, 0.2, 80), (-11.4, 3.0, 96), (-10.4, 5.6, 122), (11.7, -1.0, 88), (11.6, 1.9, 98), (10.7, 4.6, 118)):
            stand('hollow_fence', x, y, a, 0.0, 1.0, 0.05)
        stand('hollow_lamp', -3.4, -6.2, 8, 0.25); stand('hollow_lamp', 3.5, -6.6, 172, 0.25, 0.94); stand('hollow_tree', -9.4, -1.4 + 7.0, 30, 0.5, 0.9)
        return 4.6
    if key == 'pvp':
        _tint(_grain(hearth_art._put(p, 'iron_sword', o, M)), (0.84, 0.80, 0.80)); hearth_art._put(p, 'iron_door', at(0, -3.45, -0.02), M); walls((0, 3.6, 6.4), (-5.0, -2.9, 2.8), (5.0, -2.9, 2.8)); hearth_art._lamp(p, at(0, -5.0, 2.4), np.eye(3), (0, 0, 0), 0.22, 0.0)
        for i in range(10):
            a = math.radians(-9 + 198 * i / 9)
            if i not in (3, 8):
                stand('iron_seat', math.cos(a) * 10.4, math.sin(a) * 10.4, math.degrees(a) - 90, 0.9, 0.92, 0.05)
        for i, (x, y) in enumerate(((-7.6, -4.6), (7.6, -4.6), (-9.7, 0.6), (9.7, 0.6), (-8.0, 7.6), (8.0, 7.6))):
            stand('iron_banner_' + 'aabbaa'[i], x, y, rad(-0.35 * np.sign(x) * (1 if y < 0 else 1.6)), 0.2)
        for s in (-1, 1):
            n = stand('iron_brazier', s * 2.7, -6.9, s * 40, 0.55, 0.95); c = n.getPos(); hearth_art._lamp(p, np.array([c.x, c.y, c.z]) * 1.03, np.eye(3), (0, 0, 0), 0.22, 0.0)
        stand('iron_rack', -5.6, -8.2, 28, 0.9); stand('iron_post', 6.2, -8.0, -24, 0.35); stand('iron_post', 7.7, -7.2, -50, 0.35, 0.92)
        return 4.9
    hearth_art._put(p, 'bloom_lotus', o, M); hearth_art._put(p, 'bloom_arch', o, M); k.water = signature.pond(k); walls((0, 3.2, 5.0), (-3.4, -1.7, 1.2), (3.4, -1.7, 1.2)); hearth_art._lamp(p, at(0, -3.4, 2.6), np.eye(3), (0, 0, 0), 1.3, 0.0)
    rng = np.random.default_rng(11); front = -math.pi / 2; away = lambda a: abs((a - front + math.pi) % math.tau - math.pi)
    for i in range(46):                                                           # stones along the shore, none across the path
        a = front + (i + 0.5) / 46 * math.tau; r = float(signature._shore(a)) + rng.uniform(0.0, 0.4)
        if away(a) > 0.28:
            stand('bloom_stone_' + 'abc'[int(rng.integers(3))], math.cos(a) * r, math.sin(a) * r, rng.uniform(0, 360), 0.0, rng.uniform(0.5, 0.95), 0.05)
    for i in range(17):
        a = front + 0.62 + i / 16 * (math.tau - 1.24) + 0.1 * math.sin(i * 5); r = float(signature._shore(a)); q = r - rng.uniform(0.9, 2.0); x, y = math.cos(a) * q, math.sin(a) * q
        hearth_art._stand(w, p, 'bloom_pad_' + 'aabab'[i % 5], d, M, x, y, rng.uniform(0, 360), 0.0, -0.08, rng.uniform(0.8, 1.25))
        if i % 2 == 0:
            stand('bloom_reeds', math.cos(a + 0.09) * (r - 0.25), math.sin(a + 0.09) * (r - 0.25), i * 77, 0.0, rng.uniform(0.85, 1.15), 0.05)
    stand('bloom_sign', -8.8, -7.0 - 0.3, rad(-0.45), 0.0); walls((-10.6, -6.4, 0.3), (-7.0, -8.1, 0.3))
    return 3.7


# ---------------------------------------------------------------- the great landmarks of stage R5
def _door_light(p, at, dist, strength=1.1):
    hearth_art._lamp(p, at(0, -dist - 1.1, 2.7), np.eye(3), (0, 0, 0), strength, 0.0)


def _teapot(p, k, at, stand, walls):
    """Kettle: the old teapot somebody lives in, with its garden"""
    hearth_art._put(p, 'kettle_pot', k.o, k.M); k.spout = tag('kettle_pot', 'spout'); walls((0, 1.7, 5.7), (-3.9, -2.4, 2.0), (3.9, -2.4, 2.0)); _door_light(p, at, 5.9)
    for i, (x, y, s) in enumerate(((-3.0, -6.7, 1.0), (-3.9, -7.2, 0.7), (3.3, -7.0, 0.85), (-6.9, -3.6, 1.1), (7.4, -1.6, 0.9))):
        stand('kettle_pumpkin' + ('', '_b')[i % 2], x, y, i * 70, 0.0, s)
    stand('kettle_cup', 7.6, -5.2, -20, 1.3); stand('kettle_barrow', -6.4, -7.6, 130, 0.6); stand('kettle_hive', -9.0, -1.2, 20, 0.4); stand('kettle_hive', -9.3, 0.6, 50, 0.4, 0.9); stand('kettle_line', 9.4, 3.4, 80); stand('prop_bench', 4.9, -8.1, -28, 0.6)
    return 5.9


def _dome(p, k, at, stand, walls):
    """Tessera: the ruined observatory; the puzzle cube over it is placed by cube()"""
    hearth_art._put(p, 'tess_dome', k.o, k.M); walls((0, 0.2, 4.7), (-3.4, -3.6, 1.2), (3.4, -3.6, 1.2)); _door_light(p, at, 5.6)
    for i, (x, y, a) in enumerate(((-3.0, -8.0, 8), (3.0, -8.0, -8), (-7.6, -3.4, 60), (7.8, -2.4, -70))):
        stand('tess_stele' + ('', '', '_b', '')[i], x, y, a, 0.6)
    stand('tess_gear', 6.4, -6.4, 25, 1.2); stand('tess_block', -5.6, -6.6, 30, 0.8, 1.3); stand('tess_block', -6.9, -7.3, 74, 0.6, 0.9)
    for i in range(6):
        stand('tess_bulbs', (-1) ** i * 3.6, -6.6 - 1.3 * (i // 2), i * 50, 0.0, 0.72)
    return 5.6


def _tower(p, k, at, stand, walls):
    """Skyhop: the climbing tower"""
    hearth_art._put(p, 'sky_tower', k.o, k.M); k.vane = tag('sky_tower', 'vane'); walls((0, 2.4, 6.1), (-4.4, -2.0, 2.4), (4.4, -2.0, 2.4), (-8.3, -2.6, 1.5), (8.4, -0.4, 1.5), (-7.0, 7.4, 1.6)); _door_light(p, at, 6.1)
    stand('sky_sock', -6.4, -8.4, 20, 0.3); stand('sky_kite', 8.6, -6.6, -20, 0.2); stand('sky_frame', 6.0, -9.6, -40, 0.0)
    for x, y, a in ((-3.3, -8.6, 90), (3.3, -8.6, 90), (-3.5, -11.2, 86), (3.5, -11.2, 94)):
        stand('sky_fence', x, y, a)
    return 6.1


def _shop(p, k, at, stand, walls):
    """Bazaar: the Star Shop"""
    hearth_art._put(p, 'star_shop', k.o, k.M); walls((-4.9, 0.6, 4.7), (4.9, 0.6, 4.7), (0, 1.4, 5.0)); _door_light(p, at, 7.0)
    for name, x, y, a, r, s in (('prop_barrel', -4.7, -6.6, 0, 0.4, 1.0), ('prop_sacks', -5.8, -6.4, 20, 0.5, 1.0), ('prop_crate', 4.8, -6.7, 12, 0.5, 0.9), ('prop_crate', 5.8, -6.3, -25, 0.5, 0.75), ('market_rug', 6.4, -8.8, -20, 0.0, 1.0)):
        stand(name, x, y, a, r, s)
    return 7.0


GREAT = {'cozy': _teapot, 'puzzle': _dome, 'platformer': _tower, 'shop': _shop}


def tag(name, key):
    """a place written on a model by its Blender script"""
    return tuple(float(v) for v in assets3d.load(name).getTag(key).split()) or (0.0, 0.0, 0.0)


def cube(p, k, height):
    """Tessera's puzzle cube: seven cut stones round a warm heart, standing on a corner; returns the node that turns"""
    from . import fourworlds, geo
    from .kit import Builder
    root = p.node.attachNewNode('cube'); root.setMat(geo.to_mat4(np.asarray(k.M), np.asarray(k.p(0, 0, height)))); turn = root.attachNewNode('turn')
    R = geo.rot_x(-math.acos(1 / math.sqrt(3))) @ geo.rot_z(math.pi / 4); b = Builder()
    for i, (_, _, _, push) in enumerate(fourworlds.cube_parts()):
        assets3d.place(turn, f'tess_cube_{i}', R @ (np.array(tag(f'tess_cube_{i}', 'mid')) + np.array(push) * 0.16), R)
    e = fourworlds.CUBE_EDGE - 0.62; v, f = geo.box(e, e, e, -e / 2); b.add(v, f, (0.94, 0.74, 0.40), M=R); look.unlit(turn.attachNewNode(b.node('heart'))); return turn


def floaters(p, parent, i, d, M, alt, s):
    """one thing that hangs in the sky of Skyhop or Tessera"""
    if p.id == 'skyhop':
        assets3d.place(parent, 'sky_isle_' + 'abc'[i % 3], d * alt, M, s)
    else:
        a, b = 0.4 * math.sin(i * 7.0), 0.4 * math.sin(i * 4.0)
        from .geo import rot_x, rot_y
        assets3d.place(parent, 'tess_block', d * alt, np.asarray(M) @ rot_x(a) @ rot_y(b), s * 1.5)


def front(p, name, o, M, z):
    """one of the small shops on Bazaar's square"""
    hearth_art._put(p, 'front_' + name, o, M); hearth_art._lamp(p, np.asarray(o) + M @ np.array([0, -2.6, 2.4]), np.eye(3), (0, 0, 0), 0.5, 0.0)
    for x, y, r in ((-2.3, 0.6, 1.5), (0.0, 1.0, 1.7), (2.3, 0.6, 1.5)):
        hearth_art.block(p, np.asarray(o) + M @ np.array([x, y, z]), r)


def town(w, p):
    """life on Bazaar's square: a well, shade sails, rugs and goods between the shops; nothing stands on a path"""
    for name, dist, br, turn, r, s in (('market_well', 7.6, 62, 0, 1.0, 1.0), ('market_sail', 10.0, 4, 0, 0.0, 0.8), ('market_rug', 8.2, 14, 30, 0.0, 1.0), ('market_rug', 8.4, 358, -20, 0.0, 0.9), ('prop_sacks', 9.6, 5, 40, 0.5, 1.0), ('prop_crate', 9.8, 12, 15, 0.5, 0.9),
                                       ('market_tent', 12.0, 254, 0, 1.9, 1.0), ('market_rug', 9.2, 256, 10, 0.0, 1.0), ('prop_barrel', 10.2, 266, 0, 0.4, 1.0), ('market_tent', 12.6, 172, 0, 1.9, 0.95), ('prop_crate', 10.4, 180, 20, 0.5, 1.0), ('prop_sacks', 10.3, 165, 0, 0.5, 1.0)):
        d = w._frame_at(p, dist / p.R, math.radians(br)); hearth_art._stand(w, p, name, d, w._facing_basis(p, d), 0, 0, turn, r, 0.03, s)
    for br, dist in ((314, 9.4), (50, 8.6), (116, 9.4), (274, 9.0)):
        d = w._frame_at(p, dist / p.R, math.radians(br)); n = hearth_art._stand(w, p, 'hearth_lamp', d, w._facing_basis(p, d), 0, 0, br * 3, 0.25, 0.03, 0.95); c = n.getMat().xformPoint((0.585, 0, 1.98)); hearth_art._lamp(p, np.array([c[0], c[1], c[2]]), np.eye(3), (0, 0, 0), 0.0, 0.5)


def make_room(p, o, r):
    """take away what grows within r metres of o, before something bigger is put there"""
    at = _v(o)
    for n in p.node.getChildren():
        if n.getName() in GROWS and (n.getPos() - at).length() < r:
            q = n.getPos(); p.solid = [c for c in getattr(p, 'solid', []) if (c[0] - q).length() > 0.05]; n.removeNode()


GROWS = TREES + PINES + ROCKS + ('hearth_young', 'hearth_young_b', 'hearth_young_c', 'hearth_bush', 'hearth_bush_b', 'kettle_house', 'kettle_house_b', 'kettle_wheat', 'tess_block', 'tess_stele', 'tess_stele_b', 'tess_bulbs')


def mill(p, o, M, s, c=None):
    """a windmill s metres high whose sails turn"""
    from . import geo
    from direct.interval.IntervalGlobal import LerpHprInterval
    k = s / 8.3; make_room(p, o, 4.6 * k); n = hearth_art._put(p, 'kettle_mill', o, M, k, 2.3 * k); q = p.node.attachNewNode('windmill'); q.setMat(geo.to_mat4(M, np.asarray(o) + M @ (np.array(tag('kettle_mill', 'hub')) * k))); t = assets3d.place(q, 'kettle_sails', (0, 0, 0), None, k)
    if c:
        _tint(n, c); _tint(t, c)
    LerpHprInterval(t, 26.0, (0, 0, 360), startHpr=(0, 0, 0)).loop()


TINT = {'kettle': (1.12, 0.96, 0.82), 'tessera': (0.70, 0.98, 1.0), 'skyhop': (1.25, 1.10, 0.98), 'bazaar': (1.45, 1.08, 0.78), 'lumen': (0.62, 0.60, 0.78),
        'hollowmoon': (0.80, 0.94, 0.92), 'ironpeak': (1.45, 0.86, 0.66), 'bloomfall': (1.10, 0.98, 0.90)}          # what each world's old stones are made of
WOOD = {'kettle': (1.12, 0.98, 0.86), 'tessera': (0.80, 0.95, 0.98), 'skyhop': (1.12, 1.05, 0.96), 'bazaar': (1.2, 1.0, 0.8), 'lumen': (0.72, 0.68, 0.92), 'hollowmoon': (0.80, 0.84, 0.86), 'ironpeak': (1.10, 0.90, 0.80), 'bloomfall': (1.12, 1.0, 0.92)}


def _tint(n, c):
    n.setColorScale(c[0], c[1], c[2], 1); return n


def _grain(n):
    """the grain of real stone on a landmark, seen from near"""
    if look.ACTIVE:
        for c in n.find('**/+LODNode').findAllMatches('**/+GeomNode'):
            c.setShader(look.stony_shader(), 3); c.setShaderInput('grainTex', assets3d.image('hearth_ground_rock'))
    return n


def stand(p, M, o):
    """the stand under one game's picture"""
    _tint(hearth_art._put(p, 'game_stand', o, M), WOOD[p.id])
    for x in (-1.3, 0.0, 1.3):
        hearth_art.block(p, np.asarray(o) + M @ np.array([x, 0.1, 0.0]), 0.5)


def games_gate(p, M, d):
    """the gate that opens the list of all the games of this world"""
    o = d * (p.terrain.height(d) - 0.2); _tint(hearth_art._put(p, 'games_gate', o, M), WOOD[p.id])
    for x in (-2.4, 2.4):
        hearth_art.block(p, o + M @ np.array([x, 0.0, 0.0]), 0.95)


def far_place(p, kind, d, face, M, s):
    """the smaller sights of a world, some way from its village; True if this one has a new shape. face looks toward the pad, M is turned at random, s is the height"""
    o = d * (p.terrain.height(d) - 0.3); c = TINT[p.id]
    if kind == 'tower':
        low = min(p.terrain.height(hearth_art._local(p, d, M, 3.6 * math.cos(a), 3.6 * math.sin(a))) for a in np.arange(8) * math.pi / 4); o = d * max(low - 0.1, p.terrain.height(d) - 2.6)          # on a slope it stands deeper
        n = _tint(hearth_art._put(p, 'ruin_tower', o, M, s / 14.5, 3.0), c); q = n.getMat().xformPoint(tuple(float(v) for v in assets3d.load('ruin_tower').getTag('lamps').split())); hearth_art._glow(p, q, 1.5, 0.35)
    elif kind == 'arch':
        _tint(hearth_art._put(p, 'rock_arch', o, M, s / 13.5), c)
        for x, r in ((-7.2, 2.6), (6.8, 1.9)):
            hearth_art.block(p, o + M @ np.array([x * s / 13.5, 0.0, 0.0]), r)
    elif kind == 'stones':
        hearth_art.stones(p, d, s * 0.5)
    elif kind == 'blossom_tree':
        n = hearth_art._put(p, 'great_tree', o, face, 0.88, 1.8)
        for q in n.findAllMatches('**/leaf*'):
            q.setColorScale(2.35, 1.12, 2.7, 1)
    elif kind == 'dead_tree':
        hearth_art._put(p, 'hollow_tree', o, M, s / 5.4, 1.5)
    elif kind == 'spires':
        for i, (x, y, k) in enumerate(((0, 0, 4.6), (4.6, 1.6, 3.1), (-4.2, 2.6, 2.7), (-2.0, -4.4, 2.2), (3.4, -4.0, 1.7), (7.6, -1.4, 1.4))):
            q = hearth_art._local(p, d, M, x, y); hearth_art._put(p, 'iron_columns', q * (p.terrain.height(q) - 0.2 * k), hearth_art._turn(M, i * 67), k, 1.2 * k)
    elif kind == 'windmill':
        mill(p, o, face, s, (1.08, 0.98, 0.86) if p.id == 'bazaar' else None)
    elif kind == 'mesa':
        hearth_art._put(p, 'bazaar_mesa', d * (p.terrain.height(d) - 0.5), M, s / 11.0, 4.7 * s / 11.0)
    elif kind in SCENES:
        for name, x, y, up, turn, k, r in SCENES[kind]:
            q = hearth_art._local(p, d, M, x, y); make_room(p, q * p.terrain.height(q), 2.6 + r * 1.3); hearth_art._put(p, name, q * (p.terrain.height(q) - 0.15 + up), hearth_art._turn(M, turn), k, r)
    elif kind == 'monoliths':
        for i in range(7):                                                         # great slabs in a ring, a little above the ground
            a = i / 7 * math.tau; q = hearth_art._local(p, d, M, math.cos(a) * 6.8, math.sin(a) * 6.8); y = q - d * (q @ d); y /= np.linalg.norm(y); y -= q * (y @ q); k = (1.45, 1.1, 1.3, 0.95, 1.4, 1.15, 1.25)[i]
            hearth_art._put(p, 'tess_slab', q * (p.terrain.height(q) + 3.4 * k + 0.7), np.stack([np.cross(y, q), y, q], axis=1), k); hearth_art.block(p, q * p.terrain.height(q), 1.5)
    else:
        return False
    return True


PLACE = {('bazaar', 3): (17.0, 30.0)}               # sights that stand elsewhere in the new look, as in landmarks.PLACE

# small sights made of a few models: name, x, y, height over the ground, turn, size, metres a walker is kept away
SCENES = {'mushrooms': (('kettle_shroom', 0, 0, 0, 0, 1.35, 1.2), ('kettle_shroom', 5.6, 1.6, 0, 130, 0.85, 0.8), ('kettle_shroom', -4.0, 4.0, 0, 250, 0.6, 0.6), ('prop_toadstools', 2.6, -2.8, 0, 0, 1.6, 0.0)),
          'stacked': (('stone_pile', 0, 0, 0, 0, 0.95, 1.3), ('stone_pile', 3.4, 0.9, 0, 80, 0.5, 0.8), ('stone_pile', -2.8, 1.7, 0, 200, 0.34, 0.5)),
          'crystal': (('tess_stele', 0, 0, 0, 0, 1.7, 0.9), ('tess_gear', 3.0, -1.0, 0, 40, 1.4, 1.5), ('tess_stele_b', -2.6, 0.8, 0, -30, 1.3, 0.7), ('tess_block', -1.6, -2.4, 0, 20, 1.5, 0.9), ('tess_block', 1.4, 2.6, 0, 66, 1.1, 0.7)),
          'hoodoos': (('sky_pillar_a', 0, 0, 0, 0, 1.16, 2.0), ('sky_pillar_b', -7.0, 3.4, 0, 120, 1.2, 1.7), ('sky_pillar_a', -1.0, -7.4, 0, 230, 0.66, 1.3))}


def _v(a):
    from .geo import to_vec3
    return to_vec3(np.asarray(a, float))


def lines(p, w):
    """the paths people wear: from the pad to the landmark's door, to every game's kiosk and to the travel gate"""
    n = w._n_places(p); ring = 0.27 * (30.0 / p.R) ** 0.5; vd = np.asarray(p.pad_dir); out = [(vd, w._landmark_dir(p), 1.1), (vd, w._frame_at(p, ring * 1.4, w._gap(p)), 0.6)]
    return (out + [(vd, w._frame_at(p, ring, 0.6 + i / n * math.tau), 0.55) for i in range(n)])[:8]


def dress(w, p):
    """the ground with its images and paths, and grass where the world has some"""
    if p.id == 'bazaar':
        town(w, p)
    if not look.ACTIVE:
        return
    first, land, soil, rock = LAND[p.id]; p.path_lines = lines(p, w); hearth_art.ground(p, w, first, (land, soil, rock))
    if p.id in GRASS:
        hearth_art.grass(p, w, *GRASS[p.id])
