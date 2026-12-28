"""Models made in Blender (sources in art/, built by tools/build_art.py): loading, sharing and levels of detail.

    from . import assets3d
    n = assets3d.place(parent, 'hearth_rock', pos, M)      # None when the files are missing: draw the old shape then

A model file may hold
    lod0, lod1, lod2     the body, near to far
    leaf0, leaf1, leaf2  leaf cards that go with each of them (the picture is leaf_sheet)
    glow                 glass or fire that shines by itself
    glass                see-through glass
    part_<name>          a piece the game moves; its place is in the tag pivot_part_<name>. A ship's part may be split by colour: part_<name>.trim
    glow_<name>, glass_<name>    lamps and panes that go with that piece
    far                  a whole ship as one light piece, for the shop floor
    hull, hull2, trim, accent, dark      pieces of a ship that take the colours of a paint job (see paint())
Its images are assets/textures/<set>_col|_nrm|_orm.txo.pz (.txo.xz where the start of the game does not wait for them). The normals are stored in the model's own space, so a placed model
may be moved, turned and scaled evenly, but never flattened into another mesh.
"""
import lzma
import os
import sys
from pathlib import Path
from panda3d.core import Filename, LMatrix3f, LMatrix4f, LODNode, NodePath, SamplerState, StringStream, Texture, TexturePool, TransparencyAttrib, Vec3, Vec4
from . import ahead, squash

ROOT = (Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent.parent) / 'assets'      # as in game.py
SWITCH = (11.0, 32.0, 260.0)          # metres at which the next lighter mesh takes over, for a thing about 2 m tall
_cache = {}; _coming = {}; _images = {}


def on():
    """is the new look switched on? (it stays behind COZY_ART=1 until the owner says yes)"""
    return bool(os.environ.get('COZY_ART'))


def image(name):
    """one image by its file name without the ending, or None"""
    if name in _images:                   # dozens of models wear the same three images: each is unpacked once
        return _images[name]
    t = _get(_file(name))
    if t is not None:
        _images[name] = t
        t.setMinfilter(SamplerState.FT_linear_mipmap_linear); t.setMagfilter(SamplerState.FT_linear); t.setAnisotropicDegree(4)
    return t


def _file(name):
    f = ROOT / 'textures' / (name + '.txo.xz'); return f if f.exists() else f.with_suffix('.pz')


def fetch(files):
    """start reading these files side by side; whoever asks for one of them next finds it ready or nearly so"""
    for f in files:
        if f.name not in _coming and f.name.split('.')[0] not in _images and f.stem not in _cache:
            _coming[f.name] = ahead._helpers.submit(_read, f)


def ask(names):
    """the builder is about to load these models"""
    if ahead.patient():
        fetch([ROOT / 'models' / (n + '.bmz') for n in names if n not in _cache])


INDOORS = ('folk_', 'home_', 'keep', 'decor_', 'shop_', 'tier_gem', 'ship_', 'hall_', 'manor_', 'arena_', 'lodge_', 'vale_', 'tea_', 'clock_', 'sky2_', 'trade_', 'town_', 'ket_', 'fket_', 'hol_', 'fhol_', 'iro_', 'firo_', 'pri_', 'fpri_', 'bou_', 'fbou_', 'wil_', 'fwil_')        # files the start does not wait for


def warm_up(indoors=False):
    """read the images and models from the disk on a few threads while the game starts; image() and load() wait only for what is still on its way.
    indoors: called once the game is up, reads the people, the cabin, the halls and the cities on two threads, so their doors open at once"""
    if not on() or (_coming and not indoors):
        return
    from concurrent.futures import ThreadPoolExecutor
    ex = ThreadPoolExecutor(2 if indoors else 4)
    for f in sorted([*(ROOT / 'textures').glob('*.txo.?z'), *(ROOT / 'models').glob('*.bmz')], key=lambda f: (not f.name.startswith(('home', 'hearth')), -f.stat().st_size)):         # the cabin first: it is the nearest door
        if f.name.startswith(INDOORS) == indoors and f.name not in _coming and f.name.split('.')[0] not in _cache and f.name.split('.')[0] not in _images:
            _coming[f.name] = ex.submit(_read, f)
    ex.shutdown(wait=False)


def _read(f):
    """one file from the disk, or None"""
    if not f.exists():
        return None
    if f.suffix == '.xz':
        t = Texture(); t.readTxo(StringStream(lzma.decompress(f.read_bytes())), f.name); t.setName(f.name[:-7]); return t
    n = Filename.fromOsSpecific(str(f)); return TexturePool.loadTexture(n) if f.suffix == '.pz' else squash.read(f)


def _get(f):
    """the file read by warm_up, or read now"""
    w = _coming.pop(f.name, None)
    return ahead.away(_read, f) if w is None or w.cancel() else ahead.result(w)          # still waiting in the queue: do not wait for all that comes before it


def leaves(n):
    """dress a mesh of leaf cards or grass: cut out by the picture, moving in the wind, lit from both sides"""
    from . import look
    n.setTwoSided(True)
    if look.ACTIVE:
        n.setShader(look.leaf_shader(), 2); n.setShaderInput('swayAmt', 1.0)
    else:
        n.setTransparency(TransparencyAttrib.M_binary)
    return n


def load(name):
    """the shared original of a model, with its images and shader on it, or None if a file is missing"""
    if name in _cache:
        return _cache[name]
    from . import look
    f = ROOT / 'models' / (name + '.bmz'); node = _get(f)
    if node is None:
        _cache[name] = None; print('assets3d: no model', name); return None
    src = NodePath(node); top = src if src.hasTag('set') else src.getChild(0); s = top.getTag('set') or name; sheet = image((top.getTag('sheet') or 'leaf_sheet') + '_col')
    if ahead.patient():
        fetch([_file(f'{s}_{k}') for k in ('col', 'nrm', 'orm')])
    tex = [image(f'{s}_{k}') for k in ('col', 'nrm', 'orm')]
    if name in _cache:                    # the game asked for the same model while the builder was waiting for its images
        return _cache[name]
    if not all(tex) or (sheet is None and not src.find('**/leaf*').isEmpty()):
        _cache[name] = None; print('assets3d: images missing for', name); return None

    def dress(n):
        n.setTexture(tex[0])
        if look.ACTIVE:                  # the simple look draws the colour image with plain light
            look.draw_early(n); n.setShader(look.textured_shader(), 2); n.setShaderInput('nrmTex', tex[1]); n.setShaderInput('ormTex', tex[2]); n.setShaderInput('repaint', Vec4(0))
        return n
    root = NodePath(name); lod = LODNode('lod'); ln = root.attachNewNode(lod); near = 0.0
    k = (float(top.getTag('size') or 2) / 2) ** 0.7; lo, hi = src.getTightBounds(); long = (hi - lo).length(); big = long > 5.0       # big things stay in sight from far off, small ones are not drawn from the sky
    solid = sorted(src.findAllMatches('**/lod*'), key=lambda c: c.getName()); parts = [c for c in src.findAllMatches('**/+GeomNode') if c.getName().startswith('part_') or c.getName() in PAINTED]
    for i, c in enumerate(solid):
        far = (100000.0 if parts else 1200.0 if big else 90.0 if long < 2.4 else SWITCH[-1] * k) if i == len(solid) - 1 else float(top.getTag('near')) if i == 0 and top.hasTag('near') else SWITCH[i] * k
        g = ln.attachNewNode(c.getName()); dress(c).reparentTo(g); lv = src.find('**/leaf' + c.getName()[3:])
        if not lv.isEmpty():
            lv.reparentTo(g); lv.setTexture(sheet); leaves(lv)
        lod.addSwitch(far, near); near = far
    for c in parts:
        c.reparentTo(root); dress(c); p = top.getTag('pivot_' + c.getName())
        if p:
            c.setPos(*[float(v) for v in p.split()])
    for g in src.findAllMatches('**/glow*'):
        g.reparentTo(root); g.setLightOff(1)
        if look.ACTIVE:
            look.unlit(g)
    for g in src.findAllMatches('**/glass*'):
        g.reparentTo(root); g.setColor(0.55, 0.72, 0.78, 0.26); look.additive(g); g.setDepthTest(True)
    g = src.find('**/far')                                 # a ship seen from across a room: one light piece
    if not g.isEmpty():
        dress(g).reparentTo(root); g.hide()
    for t in top.getTagKeys():
        if t in ('lamps', 'hub', 'mid', 'spout', 'vane', 'mask') or t.startswith(('base_', 'fold_', 'axis_')):
            root.setTag(t, top.getTag(t))
    _cache[name] = root; ahead.breathe()
    return root


def place(parent, name, pos, M=None, scale=1.0):
    """put a copy of a model at pos; the columns of M are its own x, y (away from the visitor) and z (up)"""
    src = load(name)
    if src is None:
        return None
    n = src.copyTo(parent)
    if M is not None:
        n.setMat(LMatrix4f(LMatrix3f(*[float(M[r][c]) for c in range(3) for r in range(3)])))
    n.setPos(Vec3(*[float(v) for v in pos])); n.setScale(scale)
    return n


PAINTED = {'hull': '#efe3c8', 'hull2': '#c46a3a', 'trim': '#b98d3c', 'accent': '#3f8f8a', 'dark': '#3d3638'}       # the colours the images were painted with


def paint(n, colours):
    """repaint a placed ship: colours maps hull, hull2, trim, accent, dark to (r, g, b). Scratches, dents and dirt stay."""
    from . import look
    mask = n.getTag('mask').split()                        # slots where bare metal shows through scratches in the paint: that stays metal
    for slot, old in PAINTED.items():
        if slot not in colours:
            continue
        old = n.getTag('base_' + slot) or old; o = [int(old[i:i + 2], 16) / 255 for i in (1, 3, 5)]; new = colours[slot]
        for c in [*n.findAllMatches('**/' + slot), *n.findAllMatches('**/part_*.' + slot)]:
            if look.ACTIVE:
                c.setShaderInput('repaint', Vec4(new[0], new[1], new[2], 0.3 * o[0] + 0.5 * o[1] + 0.2 * o[2] + (2.0 if slot in mask else 0.0)))
            else:
                c.setColorScale(*[min(3.0, a / max(0.04, b)) for a, b in zip(new, o)], 1)
