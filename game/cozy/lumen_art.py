"""Lumen and Game Match in the new look (stage R5): the crown of crystals, the arena with its sword, card and pointers, the catalog machine, the telescope, the comet beacon and
the geode. The models are built by art/worlds/lumen_*.py in the frames of lumen.py, so places, distances and prompts are the old ones."""
import math
import types
import numpy as np
from . import assets3d, hearth_art, look, lumen, signature, worlds_art

CARD_W, CARD_H = 2.0, 2.67                       # the opening of the card frame as it was modelled
POINTER_H = 1.4                                  # how high a pointer was modelled


def ready():
    """may the Game Match pieces wear the new look? They are the same on Lumen and on the stage"""
    return worlds_art.ready(types.SimpleNamespace(id='lumen'))


def sword(parent):
    """the sword in the frame of models.hero_sword: blade up +z, guard near the origin"""
    return assets3d.place(parent, 'match_sword', (0, 0, 0))


def card_frame(parent, w, h):
    """the brass frame round a picture w by h; its middle is the origin and it looks to -y"""
    n = assets3d.place(parent, 'match_card', (0, 0, 0)); n.setScale(w / CARD_W, w / CARD_W, h / CARD_H); return n


def pointer(parent, side, h):
    """the lit pointer h high for PASS (side -1) or WISHLIST (side 1)"""
    return assets3d.place(parent, 'match_wish' if side > 0 else 'match_pass', (0, 0, 0), None, h / POINTER_H)


def _solid(p, o, M, *circles):
    for x, y, r in circles:
        hearth_art.block(p, np.asarray(o) + M @ np.array([x, y, 0.0]), r)


def _halo(p, o, M, at, size, a, col):
    hearth_art._glow(p, worlds_art._v(np.asarray(o) + M @ np.array(at, float)), size, a, col)


def crown(p, d, M):
    """the seven great crystals in their bed of split slate"""
    o = d * (p.terrain.height(d) - signature.SINK); hearth_art._put(p, 'lumen_crown', o, M); _solid(p, o, M, (0.4, 0.2, 5.2))
    for at, s in (((0.9, 0.5, 15.0), 5.0), ((-2.6, 0.6, 10.0), 3.6), ((3.6, -0.6, 9.0), 3.6)):
        _halo(p, o, M, at, s, 0.13, (0.45, 0.85, 0.95))


def arena(p, o, M, d):
    """the floor, the drum in its middle and four low posts"""
    hearth_art._put(p, 'match_arena', o, M); _solid(p, o, M, (0, 0, 1.5))
    for a in (0.55, 1.05, 2.1, 2.6):
        hearth_art._stand(None, p, 'match_post', d, M, 4.45 * math.cos(a), 4.45 * math.sin(a), math.degrees(a) - 90, 0.35, 0.03)
    _halo(p, o, M, (0, 0, 1.5), 1.5, 0.22, (1, 0.75, 0.45))


def catalog(p, o, M):
    """the archive machine and its turntable"""
    hearth_art._put(p, 'lumen_catalog', o, M); _solid(p, o, M, (-0.9, 0.0, 1.2), (0.9, 0.0, 1.2), (0, -2.75, 1.25)); _halo(p, o, M, (0, 0, 8.2), 1.1, 0.30, (0.45, 0.85, 0.95))


def place(p, what, d, M):
    """the telescope, the comet beacon or the cave of hidden gems"""
    o = d * (p.terrain.height(d) - 0.04)
    if what == 'telescope':
        hearth_art._put(p, 'lumen_telescope', o, M, 1.0, 1.0)
    elif what == 'beacon':
        hearth_art._put(p, 'lumen_beacon', o, M, 1.0, 0.9); _halo(p, o, M, (0, 0, 4.4), 1.6, 0.42, (1, 0.75, 0.45))
    else:
        hearth_art._put(p, 'lumen_geode', o, M); _solid(p, o, M, (-3.1, 0.6, 1.1), (3.1, 0.6, 1.1), (-2.4, 3.0, 1.1), (2.4, 3.0, 1.1), (0, 3.9, 1.3), (-3.0, -0.9, 0.7), (3.0, -0.9, 0.7)); _halo(p, o, M, (0, 2.0, 1.4), 2.4, 0.30, (0.62, 0.60, 1.0))


def stage(root):
    """the floating rock on which Game Match is played"""
    assets3d.place(root, 'match_stage', (0, 0, 0)); rng = np.random.default_rng(5)
    for i in range(9):                                                              # pieces of the same ground, far out
        a = rng.uniform(0, math.tau); r = rng.uniform(20, 36); q = rng.uniform(0, math.tau); R = np.array([[math.cos(q), -math.sin(q), 0], [math.sin(q), math.cos(q), 0], [0, 0, 1]])
        at = (math.cos(a) * r, abs(math.sin(a)) * r + 8, rng.uniform(-6, 9)); assets3d.place(root, ('lumen_slate_a', 'lumen_crystal_c', 'lumen_crystal_a')[i % 3], at, R, rng.uniform(1.3, 2.2))
