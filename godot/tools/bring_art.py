"""Brings models of the old game into Godot:  py -3.13 godot/tools/bring_art.py [name ...]

The Blender scripts in art/ leave plain arrays (art/_out/*.npz), pictures (art/textures/<set>/*.png) and movements in numbers (art/lib/moves.py).
This writes them as godot/art/models/<name>.glb and godot/art/tex/<set>_*.png. Nothing in art/ is changed, Blender is not needed.

A glb holds the nodes  body (painted by the set's pictures), leaf (cards, painted by a sheet), glow (shines by itself); people also a skeleton and movements.
Pictures:  <set>_col  colour with the baked shade in it, alpha = roughness;   <set>_nrm  direction in the model's own space, alpha = metal.
Axes: the old game looks to -Y with Z up, Godot has Y up, so (x, y, z) becomes (x, z, -y) and a figure looks to +Z.
"""
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent; ART = HERE.parent / 'art'; OUT = ART / '_out'
sys.path.insert(0, str(ART / 'lib'))
import moves  # noqa: E402

# name: (arrays, which mesh to take, more)
STILL = {
    'cabin': ('hearth_cabin', 'lod1'), 'cabin_roof': ('hearth_cabin_roof', 'lod0'), 'cabin_roof_far': ('hearth_cabin_roof', 'lod2'), 'ship_far': ('ship_acorn', 'far'), 'campfire': ('hearth_campfire', 'lod1'), 'ship': ('ship_acorn', 'all'), 'pad': ('hearth_pad', 'lod1'),
    'rock_b': ('hearth_rock_b', 'lod1'), 'rock_c': ('hearth_rock_c', 'lod1'), 'rock_d': ('hearth_rock_d', 'lod1'), 'crag': ('hearth_crag', 'lod1'), 'pebbles': ('hearth_pebbles', 'lod1'),
    'lamp': ('ket_lamp', 'lod1'), 'bench': ('ket_bench', 'lod0'), 'barrel': ('prop_barrel', 'lod1'), 'logs': ('prop_logs', 'lod1'), 'crate': ('prop_crate', 'lod1'), 'apples': ('prop_apples', 'lod1'),
    'toadstools': ('prop_toadstools', 'lod1'), 'punt': ('ket_punt', 'lod0'), 'signpost': ('finger_pole', 'lod1'), 'arrow_cabin': ('arrow_cabin', 'lod1'), 'arrow_fire': ('arrow_campfire', 'lod1'), 'arrow_tree': ('arrow_tree', 'lod1'), 'pumpkin': ('kettle_pumpkin', 'lod0'), 'boards': ('wil_walk', 'lod0'),
    'reeds': ('hearth_reeds', 'lod0'), 'fern': ('hearth_fern', 'lod0'), 'cup': ('kettle_cup', 'lod1'),
    'tent': ('old_tent', 'lod1'), 'probe': ('old_probe', 'lod1'), 'wagon': ('wil_wagon', 'lod1'), 'house_boat': ('ket_boat', 'lod1'),
}
CLIPS = ('idle', 'idle2', 'walk', 'run', 'talk', 'wave', 'sit', 'sittalk', 'polish', 'stir', 'sweep', 'read')
FOLK = {'traveller': 'folk_traveller_badger', 'fox': 'folk_critter_fox', 'mouse': 'folk_critter_mouse', 'rabbit': 'folk_critter_rabbit', 'otter': 'folk_traveller_otter', 'owl': 'folk_traveller_owl', 'ram': 'folk_traveller_ram', 'bear': 'folk_critter_bear', 'cat': 'folk_cat_tabby', 'bunny': 'folk_rabbit_lop',
        'neon_player': 'folk_neon_player', 'neon_knight': 'folk_neon_knight',
        'neon_heron': 'folk_neon2_heron', 'neon_oswin': 'folk_neon2_oswin', **{f'neon_{k}': f'folk_neon3_{k}' for k in ('fox', 'rabbit', 'mouse', 'bear', 'cube')},
        **{f'neon_{k}': f'folk_neon4_{k}' for k in ('juniper', 'clover', 'crumb')}, **{f'neon_{k}': f'folk_neon5_{k}' for k in ('bix', 'crease')}, 'neon_astra': 'folk_neon6_astra', 'neon_pane': 'folk_neon7_pane', 'neon_tock': 'folk_robot_bell'}
TOOLS = {'broom': 'folk_things_broom', 'cup_hand': 'folk_things_cup'}
SMALL = {'hearth_cabin': 2048}          # the others make do with 1024


# ------------------------------------------------------------------ pictures
def picture(png, size):
    """a picture as numbers 0..1, rows from the top, made smaller by whole steps"""
    from panda3d.core import Filename, Texture
    t = Texture('p'); assert t.read(Filename.fromOsSpecific(str(png))), png
    n = t.getNumComponents(); a = np.frombuffer(bytes(t.getRamImage()), np.uint8).reshape(t.getYSize(), t.getXSize(), n)[::-1].astype(np.float32) / 255
    a = a[:, :, ([2, 1, 0, 3] if n == 4 else [2, 1, 0])] if n > 2 else np.repeat(a[:, :, :1], 3, 2)
    while a.shape[0] > size:
        a = (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4
    return a


def save_png(f, a):
    import zlib
    a = np.clip(a * 255 + .5, 0, 255).astype(np.uint8); h, w, n = a.shape; raw = np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, -1)], 1).tobytes()
    chunk = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    f.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, {3: 2, 4: 6}[n], 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 7)) + chunk(b'IEND', b''))


def grow(col, n):
    return np.repeat(np.repeat(col, n, 0), n, 1) if n > 1 else col


def pictures(s):
    d = ART / 'textures' / s; big = SMALL.get(s, 1024); c = picture(d / f'{s}_col.png', big)[:, :, :3]; o = picture(d / f'{s}_orm.png', big)[:, :, :3]; n = picture(d / f'{s}_nrm.png', 512)[:, :, :3]
    if o.shape[0] != c.shape[0]:
        o = grow(o, c.shape[0] // o.shape[0])
    shade = .45 + .55 * o[:, :, :1]; save_png(HERE / 'art/tex' / f'{s}_col.png', np.concatenate([c * shade, o[:, :, 1:2]], 2))
    m = o[:, :, 2:3]
    while m.shape[0] > n.shape[0]:
        m = (m[0::2, 0::2] + m[1::2, 0::2] + m[0::2, 1::2] + m[1::2, 1::2]) / 4
    v = n * 2 - 1; v = np.stack([v[:, :, 0], v[:, :, 2], -v[:, :, 1]], 2); save_png(HERE / 'art/tex' / f'{s}_nrm.png', np.concatenate([v * .5 + .5, m], 2))


# ------------------------------------------------------------------ glb
class Glb:
    def __init__(self):
        self.j = dict(asset=dict(version='2.0', generator='bring_art.py'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[]); self.b = bytearray()

    def acc(self, a, kind, ct, target=None, ends=False, norm=False):
        while len(self.b) % 4: self.b.append(0)
        d = a.tobytes(); v = dict(buffer=0, byteOffset=len(self.b), byteLength=len(d))
        if target: v['target'] = target
        self.b += d; self.j['bufferViews'].append(v); q = dict(bufferView=len(self.j['bufferViews']) - 1, componentType=ct, count=len(a), type=kind)
        if norm: q['normalized'] = True
        if ends: f = np.atleast_2d(a.reshape(len(a), -1)); q.update(min=f.min(0).tolist(), max=f.max(0).tolist())
        self.j['accessors'].append(q); return len(self.j['accessors']) - 1

    def mesh(self, name, mat, pos, nrm, uv, col=None, joint=None, weight=None, extra=None):
        """corners that are the same are shared; Godot makes the lighter meshes for far away itself"""
        full = np.concatenate([np.round(np.asarray(x, np.float32), 5) for x in (pos, nrm, uv, np.ones((len(pos), 4)) if col is None else col, *(() if joint is None else (joint, weight)))], 1).astype('<f4') + 0.0
        _, first, idx = np.unique(full.view(np.dtype((np.void, full.shape[1] * 4))).ravel(), return_index=True, return_inverse=True); v = full[first]; idx = idx.ravel()
        names = [m['name'] for m in self.j['materials']]
        if mat not in names: self.j['materials'].append(dict(name=mat, doubleSided=mat.startswith('leaf'))); names.append(mat)
        n = v[:, 3:6]; n = n / np.maximum(1e-6, np.linalg.norm(n, axis=1, keepdims=True))
        at = dict(POSITION=self.acc(v[:, :3], 'VEC3', 5126, 34962, True), NORMAL=self.acc(n.astype('<f4'), 'VEC3', 5126, 34962), TEXCOORD_0=self.acc(v[:, 6:8], 'VEC2', 5126, 34962), COLOR_0=self.acc(v[:, 8:12], 'VEC4', 5126, 34962))
        if joint is not None: at.update(JOINTS_0=self.acc(v[:, 12:16].astype('<u2'), 'VEC4', 5123, 34962), WEIGHTS_0=self.acc(v[:, 16:20], 'VEC4', 5126, 34962))
        self.j['meshes'].append(dict(name=name, primitives=[dict(attributes=at, indices=self.acc(idx.astype('<u4'), 'SCALAR', 5125, 34963), material=names.index(mat))]))
        self.j['nodes'].append(dict(name=name, mesh=len(self.j['meshes']) - 1, **(extra or {}))); return len(self.j['nodes']) - 1

    def save(self, f):
        self.j['buffers'] = [dict(byteLength=len(self.b))]; h = json.dumps(self.j, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); b = bytes(self.b) + b'\0' * (-len(self.b) % 4)
        f.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(h) + len(b)) + struct.pack('<II', len(h), 0x4E4F534A) + h + struct.pack('<II', len(b), 0x004E4942) + b)


up = lambda p: np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1)
flip = lambda uv: np.stack([uv[:, 0], 1 - uv[:, 1]], 1)


def warm(pos):
    """glass and fire: brighter in the middle, where the flame is"""
    z = pos[:, 1]; t = np.abs((z - z.min()) / max(1e-6, np.ptp(z)) - .4); return np.concatenate([np.array([1., .8, .46]) - t[:, None] * np.array([.1, .42, .42]), np.ones((len(z), 1))], 1)


def still(name, src, take):
    z = np.load(OUT / (src + '.npz')); s = str(z['set']); g = Glb(); keys = [k[:-4] for k in z.files if k.endswith('_pos')]; put = lambda i: g.j['scenes'][0]['nodes'].append(i)
    if take == 'all':          # a ship: every piece in its place, as it stands on the ground
        body = [k for k in keys if not k.startswith(('glow', 'glass', 'far'))]; glow = [k for k in keys if k.startswith(('glow', 'glass'))]
    else:
        body = [take if take in keys else 'lod0']; glow = [k for k in keys if k == 'glow']
    def gather(ks):
        P = []
        for k in ks:
            piv = np.array(z['x_pivot_' + k], float) if 'x_pivot_' + k in z.files else np.zeros(3)
            if k.startswith(('glow_', 'glass_')) and 'x_pivot_part_' + k.split('_', 1)[1] in z.files: piv = np.array(z['x_pivot_part_' + k.split('_', 1)[1]], float)
            P.append(z[k + '_pos'] + piv)
        return up(np.vstack(P)), up(np.vstack([z[k + '_nrm'] for k in ks])), flip(np.vstack([z[k + '_uv'] for k in ks]))
    put(g.mesh('body', s, *gather(body)))
    if glow: p, n, u = gather(glow); put(g.mesh('glow', 'glow', p, n, u, warm(p)))
    leaf = next((k for k in ('leaf1', 'leaf0') if k in keys), None)
    if leaf: put(g.mesh('leaf', 'leaf_' + (str(np.ravel(z['x_sheet'])[0]) if 'x_sheet' in z.files else 'leaf_sheet'), up(z[leaf + '_pos']), up(z[leaf + '_nrm']), flip(z[leaf + '_uv'])))
    g.save(HERE / 'art/models' / (name + '.glb')); return s


# ------------------------------------------------------------------ people
def run(t):
    """a light trot: leaning in, arms bent, both feet off the ground for a moment"""
    s, c = math.sin(math.tau * t), math.cos(math.tau * t); k = math.cos(2 * math.tau * t)
    def leg(o):
        a = math.tau * (t + o); th = -44 * math.sin(a) - 14; kn = 18 + 78 * max(0., math.cos(a + .35)) ** 1.4; return th, kn, -(th + kn) * .42
    (a, b, d), (e, f, g) = leg(0), leg(.5)
    return moves.P(root=(0, 0, 0), _shift=(0, 0, .035 - .055 * k), hips=(9, -4 * c, 11 * s), spine=(5, 4 * c, -6 * s), chest=(4 + 2 * k, 2 * c, -13 * s), head=(-15 - 3 * k, 0, 8 * s), uarmL=(46 * s - 4, -14, 0), farmL=(-74 + 12 * s, 0, 0), handL=(-10, 0, 0), uarmR=(-46 * s - 4, 14, 0),
                   farmR=(-74 - 12 * s, 0, 0), handR=(-10, 0, 0), thighL=(a, -1, 0), shinL=b, footL=d, thighR=(e, 1, 0), shinR=f, footR=g, skirtF=(-20 - 9 * k, 0, 6 * s), skirtB=(24 + 9 * k, 0, 6 * s), cape=(26 + 7 * k, 0, 4 * s), cape2=(16 + 11 * k, 0, 7 * s),
                   tail=(20 + 9 * k, 0, 16 * s), tail2=(4 + 12 * k, 0, 20 * s), earL=(22 + 12 * k, 0, 0), earR=(22 + 12 * k, 0, 0))


# ------------------------------------------------------------------ new movements of the new game. A tool lies in the right hand and its head points to where the hand points forward
P, over, add, stand = moves.P, moves.over, moves.add, moves.stand
soft = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1., max(0., u)))
CARRY = dict(uarmR=(-14, 10, 0), farmR=(-84, 0, 0), handR=(-6, 0, 0))


def way(t, *keys):
    """between key poses (time, values): soft in and out"""
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t <= b: u = soft((t - a) / max(1e-6, b - a)); return {k: tuple(x + (y - x) * u for x, y in zip(p[k], q[k])) for k in q}
    return dict(keys[-1][1])


def tiptoe(t):
    """high knees, back bent, the net ready over the shoulder"""
    p = moves.walk(t); s = math.sin(math.tau * t)
    return over(p, spine=(16, 0, -3 * s), chest=(8, 0, -8), head=(-20, 0, 6), uarmR=(-118, 22, 0), farmR=(-58, 0, 0), handR=(-12, 0, 0), uarmL=(-30 + 6 * s, -34, 0), farmL=(-42, 0, 10), thighL=(p['thighL'][0] * 1.1 - 12, -1, 0), thighR=(p['thighR'][0] * 1.1 - 12, 1, 0))


def ready(t): return over(stand(t), hips=(6, 0, 5), spine=(14 + math.sin(math.tau * t), 0, 0), chest=(8, 0, -8), head=(-18, 0, 6), uarmR=(-118, 22, 0), farmR=(-58, 0, 0), handR=(-12, 0, 0), uarmL=(-30, -34, 0), farmL=(-42, 0, 10), thighL=(-24, -5, 0), shinL=(30, 0, 0), thighR=(8, 6, 0), shinR=(16, 0, 0))


def swing(t):
    k = way(t, (0, dict(uarmR=(-150, 20, 0), farmR=(-60, 0, 0), handR=(-14, 0, 0), spine=(-8, 0, -4), chest=(-6, 0, -16), head=(-4, 0, 6))), (.32, dict(uarmR=(-62, 0, 14), farmR=(-14, 0, 0), handR=(26, 0, 0), spine=(26, 0, 6), chest=(16, 0, 14), head=(-22, 0, -8))),
            (.62, dict(uarmR=(-50, 0, 16), farmR=(-10, 0, 0), handR=(34, 0, 0), spine=(28, 0, 6), chest=(16, 0, 14), head=(-20, 0, -8))), (1, dict(uarmR=(-40, 4, 6), farmR=(-50, 0, 0), handR=(6, 0, 0), spine=(8, 0, 2), chest=(5, 0, 2), head=(-6, 0, 0))))
    return over(stand(0), **k, uarmL=(10, -36, 0), farmL=(-30, 0, 0), thighL=(-34, -5, 0), shinL=(34, 0, 0), thighR=(14, 6, 0), shinR=(12, 0, 0))


def cast(t):
    k = way(t, (0, dict(uarmR=(-30, 8, 0), farmR=(-60, 0, 0), handR=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0))), (.42, dict(uarmR=(-128, 26, 0), farmR=(-82, 0, 0), handR=(-20, 0, 0), spine=(-12, 0, -6), chest=(-8, 0, -20))),
            (.62, dict(uarmR=(-70, 2, 8), farmR=(-12, 0, 0), handR=(10, 0, 0), spine=(15, 0, 4), chest=(8, 0, 10))), (1, dict(uarmR=(-46, 4, 4), farmR=(-32, 0, 0), handR=(4, 0, 0), spine=(4, 0, 0), chest=(2, 0, 0))))
    return over(stand(0), **k, uarmL=(-20, -20, 0), farmL=(-40, 0, 0), thighL=(-20, -5, 0), shinL=(18, 0, 0))


def wait(t): b = math.sin(math.tau * t); return over(stand(t), uarmR=(-46 + b, 4, 4), farmR=(-32 + b, 0, 0), handR=(4, 0, 0), uarmL=(-40, -2, 16), farmL=(-46, 0, 26), spine=(4, 0, 0), chest=(2, 0, 0), head=(8, 0, 3 * b))
def pull(t): b = math.sin(math.tau * t); return over(stand(t), _shift=(0, .02 * b, -.03), hips=(-6, 0, 0), spine=(-16 + 4 * b, 0, 4 * b), chest=(-8, 0, 0), head=(4, 0, 0), uarmR=(-64 + 8 * b, 2, 4), farmR=(-58 + 8 * b, 0, 0), handR=(-10, 0, 0), uarmL=(-58 + 8 * b, -2, 18), farmL=(-60, 0, 26), thighL=(-30, -8, 0), shinL=(26, 0, 0), thighR=(4, 9, 0), shinR=(24, 0, 0))


def dig(t):
    k = way(t, (0, dict(uarmR=(-60, 4, 0), farmR=(-40, 0, 0), handR=(50, 0, 0), spine=(4, 0, 0), chest=(2, 0, 0), head=(10, 0, 0))), (.2, dict(uarmR=(-72, 4, 0), farmR=(-52, 0, 0), handR=(60, 0, 0), spine=(-4, 0, 0), chest=(-2, 0, 0), head=(12, 0, 0))), (.36, dict(uarmR=(-26, 4, 4), farmR=(-22, 0, 0), handR=(84, 0, 0), spine=(24, 0, 0), chest=(12, 0, 0), head=(6, 0, 0))),
            (.55, dict(uarmR=(-22, 4, 4), farmR=(-26, 0, 0), handR=(70, 0, 0), spine=(28, 0, 0), chest=(14, 0, 0), head=(4, 0, 0))), (.76, dict(uarmR=(-62, 24, -20), farmR=(-48, 0, 0), handR=(20, 0, 0), spine=(2, 0, -16), chest=(0, 0, -24), head=(8, 0, 20))), (1, dict(uarmR=(-40, 6, 0), farmR=(-50, 0, 0), handR=(30, 0, 0), spine=(4, 0, 0), chest=(2, 0, 0), head=(8, 0, 0))))
    return over(stand(0), **k, uarmL=(k['uarmR'][0] - 6, -2, 24), farmL=(k['farmR'][0] - 14, 0, 26), thighL=(-26, -6, 0), shinL=(26, 0, 0), thighR=(6, 8, 0), shinR=(14, 0, 0))


def pick(t):
    d = moves.pulse(t, .0, .86, .3); return add(over(stand(0), uarmR=(-10 - 52 * d, 4, 0), farmR=(-16 - 12 * d, 0, 0), handR=(-8, 0, 0), uarmL=(4 - 14 * d, -10 - 14 * d, 0)), _shift=(0, 0, -.13 * d), hips=(12 * d, 0, 0), spine=(30 * d, 0, 0), chest=(16 * d, 0, 0), head=(-18 * d, 0, 0), thighL=(-52 * d, 0, 0), shinL=(78 * d, 0, 0), footL=(-24 * d, 0, 0), thighR=(-34 * d, 0, 0), shinR=(70 * d, 0, 0), footR=(-24 * d, 0, 0))


def show(t):
    """look what I have!"""
    b = math.sin(math.tau * t); return over(stand(t), _shift=(0, 0, .012 * b), hips=(0, 0, 0), spine=(-6, 0, 0), chest=(-6, 0, 0), head=(-10 + 2 * b, 0, 4 * b), jaw=9, uarmL=(-128 + 2 * b, 6, 0), farmL=(-34, 0, 16), handL=(-30, 0, 0), uarmR=(-128 + 2 * b, -6, 0), farmR=(-34, 0, -16), handR=(-30, 0, 0), thighR=(0, 5, 0), shinR=(1, 0, 0), footR=(0, 0, 0), earL=(-10, 0, 0), earR=(-10, 0, 0), tail=(6, 0, 18 * b))


def give(t):
    k = moves.pulse(t, .05, .95, .2); return add(over(stand(0), uarmR=(-4 - 58 * k, 4, 0), farmR=(-18 - 26 * k, 0, -8 * k), handR=(-8 - 50 * k, 0, 0), uarmL=(4 - 56 * k, -4, 0), farmL=(-18 - 28 * k, 0, 8 * k), handL=(-8 - 50 * k, 0, 0)), spine=(9 * k, 0, 0), head=(4 * k, 0, 0))


def shake(t):
    b = math.sin(math.tau * t); return over(stand(0), _shift=(0, -.02 + .03 * b, -.02), hips=(6, 0, 0), spine=(10 + 9 * b, 0, 0), chest=(6 + 5 * b, 0, 0), head=(-12 - 8 * b, 0, 0), uarmL=(-82 - 8 * b, -4, 0), farmL=(-14 + 12 * b, 0, 8), handL=(-20, 0, 0), uarmR=(-82 - 8 * b, 4, 0), farmR=(-14 + 12 * b, 0, -8), handR=(-20, 0, 0), thighL=(-28, -6, 0), shinL=(24, 0, 0), thighR=(12, 8, 0), shinR=(10, 0, 0), earL=(16 * b, 0, 0), earR=(16 * b, 0, 0), tail=(10 * b, 0, 0))


def doze(t):
    """asleep where they sit; the head sinks, starts, and sinks again"""
    d = soft(t / .7) if t < .8 else 1 - soft((t - .8) / .08) if t < .88 else 0; return over(moves.sit(t), spine=(9 + 8 * d, 0, 3 * d), chest=(5 + 6 * d, 0, 0), head=(6 + 34 * d, 9 * d, 0), uarmL=(-14, -4, 0), farmL=(-40, 0, 24), uarmR=(-14, 4, 0), farmR=(-42, 0, -24))


def cheer(t):
    b = abs(math.sin(math.tau * t)); s = math.sin(2 * math.tau * t); return over(stand(0), _shift=(0, 0, .13 * b), hips=(0, 0, 0), spine=(-4, 0, 0), chest=(-4, 0, 0), head=(-10, 6 * s, 0), jaw=11, uarmL=(-20, -128 - 14 * b, 0), farmL=(-20, 0, 0), uarmR=(-20, 128 + 14 * b, 0), farmR=(-20, 0, 0), thighL=(-24 * (1 - b), -4, 0), shinL=(38 * (1 - b), 0, 0), footL=(-12 * (1 - b) + 24 * b, 0, 0), thighR=(-24 * (1 - b), 5, 0), shinR=(38 * (1 - b), 0, 0), footR=(-12 * (1 - b) + 24 * b, 0, 0), earL=(20 - 40 * b, 0, 0), earR=(20 - 40 * b, 0, 0), tail=(20 * b, 0, 0))


carried = lambda f: lambda t: over(f(t), **{k: tuple(a + b * .12 for a, b in zip(v, f(t).get(k, (0, 0, 0)))) for k, v in CARRY.items()})
# name: (movement, rounds in a second)
NEW = {'run': (run, 1.65), 'idle_t': (carried(moves.idle), .22), 'walk_t': (carried(moves.walk), 1.15), 'run_t': (carried(run), 1.65), 'tiptoe': (tiptoe, .95), 'ready': (ready, .3), 'swing': (swing, 1.9), 'cast': (cast, 1.2), 'wait': (wait, .25), 'pull': (pull, 1.5), 'dig': (dig, 1.0), 'pick': (pick, 1.7), 'show': (show, .4), 'give': (give, .8), 'shake': (shake, 2.6), 'doze': (doze, .16), 'cheer': (cheer, 1.1)}
ONCE = ('swing', 'cast', 'dig', 'pick', 'give')

# seen from above, a figure needs a large head and short, sure legs: how each bone's part is stretched (x, y, z) about its joint
STOUT = dict(root=(1, 1, 1), hips=(1.08, 1.08, .74), spine=(1.08, 1.08, .8), chest=(1.06, 1.06, .84), head=(1.55, 1.5, 1.5), jaw=(1.55, 1.5, 1.5), ear=(1.45, 1.45, 1.35), uarm=(1.14, 1.14, .8), farm=(1.16, 1.16, .8), hand=(1.4, 1.4, 1.25),
             thigh=(1.12, 1.12, .62), shin=(1.14, 1.14, .62), foot=(1.34, 1.3, 1.15), skirt=(1.06, 1.06, .68), cape=(1.1, 1.05, .74), cape2=(1.1, 1.05, .74), tail=(1.35, 1.2, 1.25), tail2=(1.35, 1.2, 1.25))


def stout(bones):
    """the new place of every joint and the stretch round it"""
    J, K, at = {n: np.array(j, float) for n, _, j in bones}, {}, {}
    for n, par, _ in bones:
        K[n] = np.array(STOUT.get(n.rstrip('LRFB') if n not in STOUT else n, (1, 1, 1)), float); at[n] = J[n].copy() if par is None else at[par] + (J[n] - J[par]) * K[par]
    low = min(at[f'foot{s}'][2] - (J[f'foot{s}'][2]) * K[f'foot{s}'][2] for s in 'LR')                # feet back on the ground
    return J, K, {n: p - np.array([0, 0, low]) for n, p in at.items()}


def folk(name, src):
    z = np.load(OUT / (src + '.npz')); s = str(z['set']); rig = str(np.ravel(z['x_rig'])[0]); bones, clips = moves.RIGS[rig]; g = Glb(); pos = z['lod0_pos'].astype(float); ji, w = z['lod0_joint'].astype(int), z['lod0_weight'].astype(float); nrm = z['lod0_nrm']
    names = [b[0] for b in bones]
    if rig == 'biped': J, K, at = stout(bones)
    else: J = at = {n: np.array(j, float) for n, _, j in bones}; K = {n: np.ones(3) for n in J}
    A = np.array([at[n] for n in names]); B = np.array([J[n] for n in names]); S = np.array([K[n] for n in names])
    q = sum(w[:, i:i + 1] * (A[ji[:, i]] + (pos - B[ji[:, i]]) * S[ji[:, i]]) for i in range(4))
    tri = q.reshape(-1, 3, 3)                                                                         # stretching turns the skin a little: scale the directions back
    nn = sum(w[:, i:i + 1] * nrm / S[ji[:, i]] for i in range(4)); nn /= np.maximum(1e-6, np.linalg.norm(nn, axis=1, keepdims=True)); assert len(tri)
    col = z['lod0_col'].copy(); col[:, 2] = 0                                                         # red and green: where the two dyes go; alpha below .6: eyes that shine
    first = len(g.j['nodes'])
    for n, par, _ in bones:
        d = at[n] - (at[par] if par else 0); g.j['nodes'].append(dict(name=n, translation=[round(float(v), 5) for v in (d[0], d[2], -d[1])], children=[]))
        if par: g.j['nodes'][first + names.index(par)]['children'].append(first + names.index(n))
    for q_ in g.j['nodes']:
        if not q_['children']: del q_['children']
    inv = np.zeros((len(names), 16), '<f4')
    for i, n in enumerate(names): p = at[n]; m = np.eye(4); m[:3, 3] = -np.array([p[0], p[2], -p[1]]); inv[i] = m.T.ravel()
    g.j['skins'] = [dict(joints=[first + i for i in range(len(names))], inverseBindMatrices=g.acc(inv, 'MAT4', 5126), skeleton=first)]
    b = g.mesh('body', s, up(q), up(nn), flip(z['lod0_uv']), col, ji, w, dict(skin=0)); g.j['scenes'][0]['nodes'] = [first, b]; g.j['animations'] = []
    todo = {c: clips[c] for c in CLIPS if c in clips} | (NEW if rig == 'biped' else {}); N = 24
    for c, (f, rate) in todo.items():
        times = g.acc((np.arange(N + 1, dtype='<f4') / N / rate), 'SCALAR', 5126, ends=True); an = dict(name=c, channels=[], samplers=[]); poses = [f(i / N if c in ONCE else i % N / N) for i in range(N + 1)]
        def track(i, path, out, kind):
            an['samplers'].append(dict(input=times, output=g.acc(out.astype('<f4'), kind, 5126), interpolation='LINEAR')); an['channels'].append(dict(sampler=len(an['samplers']) - 1, target=dict(node=first + i, path=path)))
        for i, (n, par, _) in enumerate(bones):
            Q = np.array([moves.quat(*(tuple(p.get(n, (0, 0, 0))) if isinstance(p.get(n, (0, 0, 0)), (tuple, list)) else (p[n], 0, 0))) for p in poses]); Q = np.stack([Q[:, 0], Q[:, 2], -Q[:, 1], Q[:, 3]], 1)
            for k in range(1, len(Q)):
                if Q[k] @ Q[k - 1] < 0: Q[k] = -Q[k]
            track(i, 'rotation', Q, 'VEC4')
            mv = np.array([np.array(p.get('_' + n, (0, 0, 0)), float) + (np.array(p.get('_shift', (0, 0, 0)), float) if par is None else 0) for p in poses])
            if np.abs(mv).max() > 1e-6 or par is None: d = at[n] - (at[par] if par else 0); mv = mv * (K[par] if par else np.array([1, 1, .72 if rig == 'biped' else 1])) + d; track(i, 'translation', up(mv), 'VEC3')
        g.j['animations'].append(an)
    g.save(HERE / 'art/models' / (name + '.glb')); return s


# ------------------------------------------------------------------ trees of our own for the view from above
def tube(path, rad, sides=12, wob=0., seed=0):
    r = np.random.default_rng(seed); P, R = np.array(path, float), np.array(rad, float); off = r.uniform(-1, 1, (len(P), sides)); V, U = [], []
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(d, a)
        for k in range(sides + 1):
            t = math.tau * k / sides; q = R[i] * (1 + wob * off[i, k % sides]); V.append(p + (a * math.cos(t) + b * math.sin(t)) * q); U.append((k / sides * 2, np.linalg.norm(P[:i + 1][-1] - P[0]) * .6))
    V, U = np.array(V), np.array(U); F = []
    for i in range(len(P) - 1):
        for k in range(sides): a = i * (sides + 1) + k; F += [(a, a + sides + 1, a + 1), (a + 1, a + sides + 1, a + sides + 2)]
    F = np.array(F); n = np.zeros_like(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for k in range(3): np.add.at(n, F[:, k], fn)
    for i in range(len(P)): a, b = i * (sides + 1), i * (sides + 1) + sides; n[a] = n[b] = n[a] + n[b]
    n /= np.maximum(1e-9, np.linalg.norm(n, axis=1, keepdims=True)); c = V - np.repeat(P, sides + 1, 0)
    if (n * c).sum() < 0: n = -n; F = F[:, ::-1]
    return V, n, U, F


def lump(c, r, seed, n=2):
    """a soft uneven ball: the dark inside of a crown, so that no sky shines through it"""
    g = (1 + 5 ** .5) / 2; V = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)], float); V /= np.linalg.norm(V[0])
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(n):
        V = list(map(np.array, V)); mid, G = {}, []
        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid: p = V[a] + V[b]; V.append(p / np.linalg.norm(p)); mid[k] = len(V) - 1
            return mid[k]
        for a, b, d in F: x, y, w = m(a, b), m(b, d), m(d, a); G += [(a, x, w), (b, y, x), (d, w, y), (x, y, w)]
        F = G; V = np.array(V)
    k = 1 + .07 * np.sin(V @ np.array([5.1, 3.3, 4.2]) + seed) + .05 * np.sin(V @ np.array([-3.7, 6.1, 2.2]) + 2 * seed); return np.array(c) + V * k[:, None] * np.array(r), V, np.array(F)


def tree(name, seed, tall, lumps, thick=.2, sheet='leaf_leaf_sheet', card=.98, per=46, tone=1.):
    """a short trunk with roots and a plump crown made of soft heaps: every heap a dark core with leaf cards lying on it like feathers"""
    r = np.random.default_rng(seed); g = Glb(); parts = []; sway = r.uniform(-.12, .12, 2)
    parts.append(tube([(0, 0, -.3), (0, 0, 0), (.01, 0, .16), (sway[0] * .4, sway[1] * .4, tall * .5), (sway[0], sway[1], tall)], [thick * 1.95, thick * 1.7, thick * 1.2, thick * .86, thick * .74], 14, .06, seed))
    for i in range(6):
        a = math.tau * i / 6 + r.uniform(-.3, .3); L = r.uniform(.36, .56) * thick / .2; ca, sa = math.cos(a), math.sin(a)
        parts.append(tube([(ca * thick * .5, sa * thick * .5, .24), (ca * L * .62, sa * L * .62, .09), (ca * L, sa * L, -.04), (ca * L * 1.3, sa * L * 1.3, -.16)], [thick * .5, thick * .36, thick * .2, thick * .06], 7, .08, seed + i))
    for i, (c, rad) in enumerate(lumps):
        c = np.array(c, float)
        if i: parts.append(tube([(sway[0] * .8, sway[1] * .8, tall * .72), tuple(np.array([sway[0], sway[1], tall]) * .5 + c * .5 - np.array([0, 0, .1])), tuple(c)], [thick * .5, thick * .34, thick * .2], 7, .06, seed + 20 + i))
    P, N, U, C = [], [], [], []
    for V, n, u, F in parts:
        F = F.ravel(); P.append(V[F]); N.append(n[F]); U.append(u[F]); h = np.clip(V[F][:, 2] / tall, 0, 1); C.append(np.stack([.55 + .4 * h] * 3 + [np.ones(len(F))], 1))
    g.j['scenes'][0]['nodes'].append(g.mesh('bark', 'bark', up(np.vstack(P)), up(np.vstack(N)), np.vstack(U), np.vstack(C)))
    top = max(c[2] + q for c, q in lumps); low = min(c[2] - q for c, q in lumps); mid = np.array([0, 0, (top + low) / 2]); P, N, U, C = [], [], [], []
    lit = lambda p: np.clip((p[..., 2] - low) / (top - low), 0, 1)
    for i, (c, q) in enumerate(lumps):                                                          # the cores
        V, n, F = lump(c, (q * .78, q * .78, q * .7), seed + i); F = F.ravel(); P.append(V[F]); N.append(n[F]); U.append(np.full((len(F), 2), -1.)); h = lit(V[F]); C.append(np.stack([.42 + .4 * h, np.zeros(len(h)), np.zeros(len(h)), np.ones(len(h))], 1))
    for i, (c, q) in enumerate(lumps):
        c = np.array(c, float); m = max(26, int(per * (q / .8) ** 2))
        for k in range(m):                                                                      # evenly spread over the heap
            z = 1 - 1.72 * (k + .5) / m; a = k * 2.39996 + seed + i; h = math.sqrt(max(0, 1 - z * z)); d = np.array([math.cos(a) * h, math.sin(a) * h, z]); p = c + d * q * np.array([1, 1, .92]) * r.uniform(.86, 1.02)
            if any(np.linalg.norm((p - np.array(o)) / (w * .74)) < 1 for j, (o, w) in enumerate(lumps) if j != i): continue
            lean = d + r.uniform(-.34, .34, 3); lean /= np.linalg.norm(lean); x = np.cross(lean, (0, 0, 1.) if abs(lean[2]) < .95 else (1., 0, 0)); x /= np.linalg.norm(x); y = np.cross(lean, x); t = r.uniform(0, math.tau); x, y = x * math.cos(t) + y * math.sin(t), y * math.cos(t) - x * math.sin(t)
            w = card * r.uniform(.42, .6) * min(1.15, .62 + .4 * q); tile = r.integers(0, 4); u0, v0 = (tile % 2) * .5, (tile // 2) * .5; e = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            cr = [p + (x * a_ + y * b_) * w - lean * .16 * w * (a_ * a_ + b_ * b_) for a_, b_ in e]; cu = [(u0 + (a_ * .5 + .5) * .5, v0 + (b_ * .5 + .5) * .5) for a_, b_ in e]; ph = r.uniform()
            nn = [(lambda v: v / np.linalg.norm(v))(.6 * (v - c) / q + .4 * (v - mid) + np.array([0, 0, .12])) for v in cr]
            for o in (0, 1, 2, 0, 2, 3): P.append(cr[o][None]); N.append(nn[o][None]); U.append(np.array([cu[o]])); C.append(np.array([[.52 + .48 * float(lit(cr[o])) ** .8, ph, 1., 1.]]))
    g.j['scenes'][0]['nodes'].append(g.mesh('leaf', sheet, up(np.vstack(P)), up(np.vstack(N)), np.vstack(U), np.clip(np.vstack(C) * np.array([tone, 1, 1, 1]), 0, 1)))
    g.save(HERE / 'art/models' / (name + '.glb'))


TREES = {
    'tree_a': dict(seed=3, tall=1.5, lumps=[((0, 0, 2.55), 1.12), ((.78, .2, 2.12), .82), ((-.74, .3, 2.2), .8), ((-.1, -.72, 2.1), .84), ((.12, .1, 3.22), .82)]),
    'tree_b': dict(seed=8, tall=1.35, lumps=[((0, .05, 2.3), 1.05), ((-.8, -.15, 1.98), .74), ((.7, -.34, 2.0), .78), ((.3, .68, 2.1), .76), ((-.18, 0, 2.96), .74)], thick=.19),
    'tree_c': dict(seed=14, tall=1.75, lumps=[((0, 0, 2.75), .98), ((.5, -.42, 2.4), .74), ((-.56, .2, 2.46), .74), ((.05, .05, 3.5), .74)], thick=.17),
    'bush_a': dict(seed=21, tall=.3, lumps=[((0, 0, .42), .52), ((.44, .1, .34), .4), ((-.4, .14, .36), .4)], thick=.07, card=.8, per=60),
    'bush_b': dict(seed=25, tall=.3, lumps=[((0, 0, .46), .5), ((.3, -.26, .32), .36)], thick=.07, card=.76, per=60),
}


def main(only):
    (HERE / 'art/models').mkdir(parents=True, exist_ok=True); (HERE / 'art/tex').mkdir(parents=True, exist_ok=True); sets = set(); want = lambda n: not only or n in only
    for n, (src, take) in STILL.items():
        if want(n): sets.add(still(n, src, take)); print('model', n)
    for n, src in FOLK.items():
        if want(n): sets.add(folk(n, src)); print('figure', n)
    for n, kw in TREES.items():
        if want(n): tree(n, **kw); print('tree', n)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: list(ex.map(pictures, sorted(sets)))
    if not only:
        for s in ('leaf_sheet', 'wild_sheet'): save_png(HERE / 'art/tex' / f'{s}.png', picture(ART / 'textures' / s / f'{s}_col.png', 1024))
        for k in ('grass', 'rock', 'soil'): save_png(HERE / 'art/tex' / f'ground_{k}.png', picture(ART / 'textures/hearth_ground' / f'hearth_ground_{k}.png', 1024)[:, :, :3])
    for f in (HERE / 'art/tex').glob('*.png'):                                  # tell Godot to pack them for the graphics card, with smaller copies for far away
        i = f.with_suffix('.png.import')
        if not i.exists():
            i.write_text(f'[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://art/tex/{f.name}"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=false\nmipmaps/generate=true\nroughness/mode=0\nprocess/fix_alpha_border=false\ndetect_3d/compress_to=0\n', encoding='utf8')
    print(len(sets), 'sets of pictures')


if __name__ == '__main__':
    main(set(sys.argv[1:]))
