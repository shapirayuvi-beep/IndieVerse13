"""Build the Blender models:  py -3.13 tools/build_art.py [name ...] [--force] [--fast] [--pack]

Runs art/**/<name>.py in Blender for every model whose script (or art/lib) is newer than its .bmz, a few at a time, then turns
the arrays into game/assets/models/<name>.bmz. --fast bakes small images for a quick look, --pack only packs
the finished images and models again, --models only the models. BLENDER sets another blender.exe.
"""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

GAME = Path(__file__).resolve().parent.parent; ART = GAME.parent / 'art'; OUT = GAME / 'assets' / 'models'
sys.path.insert(0, str(GAME))          # the game's own modules: cozy.squash, cozy.assets3d
BLENDER = os.environ.get('BLENDER', r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')


def in_order(idx, n, size=16):
    """the same triangles in an order that lets the graphics card use a corner again while it still remembers it (Sander, Nehab and Barczak's "Tipsify").
    Returns the triangles with the corners numbered as they are first used, and the old number of each new corner"""
    tri = np.asarray(idx).reshape(-1, 3); live = np.bincount(tri.ravel(), minlength=n); start = np.concatenate([[0], np.cumsum(live)]).tolist()
    owner = (np.argsort(tri.ravel(), kind='stable') // 3).tolist(); live = live.tolist(); T = tri.tolist(); done = bytearray(len(T)); when = [0] * n; now = size + 1; dead, out, scan, f = [], [], 0, 0
    while f >= 0:
        ring = []
        for t in owner[start[f]:start[f + 1]]:
            if not done[t]:
                done[t] = 1; out.append(t)
                for v in T[t]:
                    dead.append(v); ring.append(v); live[v] -= 1
                    if now - when[v] > size:
                        when[v] = now; now += 1
        best, f = -1, -1
        for v in ring:                                  # go on round the corner that has waited longest and will still be remembered
            if live[v] > 0:
                p = now - when[v] if now - when[v] + 2 * live[v] <= size else 0
                if p > best:
                    best, f = p, v
        while f < 0 and dead:
            v = dead.pop(); f = v if live[v] > 0 else -1
        while f < 0 and scan < n:
            f = scan if live[scan] > 0 else -1; scan += 1
    flat = tri[out].ravel(); old, first = np.unique(flat, return_index=True); old = old[np.argsort(first)]; new = np.zeros(n, np.int64); new[old] = np.arange(len(old)); return new[flat], old


def to_bam(name):
    sys.path.insert(0, str(GAME)); from cozy import squash
    from panda3d.core import (Filename, Geom, GeomNode, GeomTriangles, GeomVertexArrayFormat, GeomVertexData, GeomVertexFormat, NodePath)
    a = GeomVertexArrayFormat()
    for col, n, kind in (('vertex', 3, Geom.C_point), ('normal', 3, Geom.C_normal), ('color', 1, Geom.C_color), ('texcoord', 2, Geom.C_texcoord)):
        a.addColumn(col, n, Geom.NT_packed_dabc if col == 'color' else Geom.NT_float32, kind)
    d = np.load(ART / '_out' / (name + '.npz')); folk = 'lod0_joint' in d.files; wide = 11 if folk else 9
    if folk:                                                                                # a figure: the four bones each corner follows, and how much (game/cozy/folk.py)
        a.addColumn('joint', 4, Geom.NT_uint8, Geom.C_index); a.addColumn('weight', 4, Geom.NT_uint8, Geom.C_other)
    f = GeomVertexFormat(); f.addArray(a); f = GeomVertexFormat.registerFormat(f)
    root = NodePath(name); root.setTag('set', str(d['set']))
    for k in d.files:
        if k.startswith('x_'):
            root.setTag(k[2:], ' '.join(str(v) for v in np.ravel(d[k])))
    halls = str(d['set']).startswith('hall_') and len(d['lod0_pos']) > 2700                                               # rooms are melted from one step of each model, so the dense mesh stays here: it was only needed for the baking (things under 900 triangles keep theirs)
    for key in sorted(k[:-4] for k in d.files if k.endswith('_pos')):
        if halls and key == 'lod0':
            continue
        pos = d[key + '_pos']; col = d[key + '_col'] if key + '_col' in d.files else np.ones((len(pos), 4))
        if key == 'glow' and key + '_col' not in d.files:                                   # warm glass: brighter in the middle, where the flame is
            z = pos[:, 2]; t = np.abs((z - z.min()) / max(1e-6, np.ptp(z)) - 0.4)
            col[:, :3] = np.array([1.0, 0.80, 0.46]) - t[:, None] * np.array([0.1, 0.42, 0.42])
            if 'x_tint' in d.files:
                col[:, :3] = d['x_tint']
        c = np.clip(col * 255 + 0.5, 0, 255).astype('<u4'); c = c[:, 3] << 24 | c[:, 0] << 16 | c[:, 1] << 8 | c[:, 2]      # colour in 4 bytes
        # numbers finer than the eye can tell only fill the download: a quarter of a millimetre (one on a building), a degree (the image knows the direction better), a quarter of a dot in a 2048 image
        rnd = lambda v, k: np.round(np.asarray(v, float) * k) / k + 0.0
        full = np.zeros((len(pos), wide), '<f4'); full[:, :3] = rnd(pos, 1024 if np.ptp(pos, axis=0).max() > 6 else 2048 if folk else 4096); full[:, 3:6] = rnd(d[key + "_nrm"], 8 if folk else 64); full[:, 7:9] = rnd(d[key + '_uv'], 4096 if folk else 8192); full.view('<u4')[:, 6] = c          # the colour's bits go in as they are: read as a number some are 'not a number' and change
        if folk:
            wt = np.floor(d[key + '_weight'] * 15 + 0.5).astype(int) * 17; wt[:, 0] += 255 - wt.sum(1); full.view('u1').reshape(len(pos), -1)[:, 36:40] = np.where(wt > 0, d[key + '_joint'], 0); full.view('u1').reshape(len(pos), -1)[:, 40:44] = wt
        _, first, idx = np.unique(full.view(np.dtype((np.void, wide * 4))).ravel(), return_index=True, return_inverse=True); v = full[first]            # share equal corners
        idx, old = in_order(idx, len(v)); v = v[old]
        vd = GeomVertexData(key, f, Geom.UH_static); vd.uncleanSetNumRows(len(v)); memoryview(vd.modifyArray(0)).cast('B')[:] = v.tobytes()
        t = GeomTriangles(Geom.UH_static); t.setIndexType(Geom.NT_uint32 if len(v) > 65000 else Geom.NT_uint16)
        ia = t.modifyVertices(); ia.uncleanSetNumRows(idx.size)
        memoryview(ia).cast('B')[:] = idx.ravel().astype('<u4' if len(v) > 65000 else '<u2').tobytes()
        g = Geom(vd); g.addPrimitive(t); gn = GeomNode({'lod1': 'lod0', 'lod2': 'lod1'}.get(key, key) if halls else key); gn.addGeom(g); root.attachNewNode(gn)
    OUT.mkdir(parents=True, exist_ok=True); squash.write(root.node(), OUT / (name + '.bmz'), late(name))


# sets whose directions ship at 1024: what is held close to the eye. The others make do with 512: great landmarks of stone and wood get their near detail from the ground's grain image
FINE = {'hearth_cabin', 'hearth_door', 'home_hearth', 'home_walls'}
# sets whose colour ships at 1024 too: rocks (the grain image sharpens them near the eye) and what is seen small or from afar. This paid for the people of stage R6
SHARP = {'hall_manor', 'hall_tea', 'hall_clock', 'hall_shop'}       # rooms' walls and floors: patterns seen from close by, so their colours stay at 2048
PLAIN = {'town_kbig', 'town_kware', 'town_kroom', 'town_kshelf', 'folk_kettle', 'belt_things', 'town_kstreet', 'town_kpot', 'town_hthings', 'town_ithings', 'town_bthings', 'town_wthings', 'town_pthings', 'town_igreat', 'town_hgreat', 'town_pwall', 'ship_acorn', 'hearth_caves', 'hearth_rocks', 'old_stones', 'old_things', 'world_things', 'shop_big', 'shop_small',
         'iron_things', 'kettle_things', 'tess_things', 'sky_things', 'bazaar_things', 'lumen_things', 'hollow_things', 'bloom_things', 'camp_props', 'village_signs', 'hearth_cabin_roof', 'great_tree', 'hearth_tree', 'keepsakes', 'iron_sword', 'sky_tower',        # this line paid for the ships of R7, the next for the halls of R8
         'hearth_pad', 'bloom_arch', 'bloom_lotus', 'lumen_crown', 'lumen_arena', 'lumen_play', 'kettle_pot', 'bazaar_fronts', 'star_shop', 'tess_dome', 'hollow_skull', 'home_board', 'wish_stall', 'hearth_campfire', 'travel_gate',
         'ship_whale', 'ship_needle', 'ship_manta', 'ship_prism', 'ship_lantern', 'ship_bumble', 'ship_teapot', 'ship_saucer', 'home_rugs'}


def late(name):
    """is this file read only once the game is up? Then it is packed as small as it goes (squash.py)"""
    return not name.startswith('folk_moves')          # since C3 the images of the home planet too: 5 MB less to download for a slightly longer start; its models stay quick to open


def squeeze():
    """pack what was built before in the same way, bit for bit the same content"""
    import zlib
    from concurrent.futures import ProcessPoolExecutor
    fs = [f for f in [*(GAME / 'assets' / 'textures').glob('*.txo.pz'), *(GAME / 'assets' / 'textures').glob('*.xz'), *OUT.glob('*.bmz')] if late(f.name) and (f.suffix != '.bmz' or not f.name.startswith('hearth_'))]
    with ProcessPoolExecutor(6) as ex:
        print('squeezed', len(fs), 'files, bytes saved', sum(ex.map(_squeeze, fs, chunksize=4)))


def _swap(f, b, same):
    """b in place of the file f, only when it is smaller and opens to the very same bytes"""
    a = f.read_bytes(); assert same(a) == same(b), f
    if len(b) >= len(a):
        return 0
    t = f.with_suffix('.tmp'); t.write_bytes(b); t.replace(f); return len(a) - len(b)


def _squeeze(f):
    import lzma, struct, zlib
    from cozy import squash
    a = f.read_bytes(); n = 0
    if f.suffix == '.pz':
        raw = zlib.decompress(a); b = squash.tight(raw, image=True); g = f.with_suffix('.xz'); g.write_bytes(b); import lzma; assert lzma.decompress(g.read_bytes()) == raw; f.unlink(); n = len(a) - len(b)
    elif f.suffix == '.xz':
        n = _swap(f, squash.tight(lzma.decompress(a), image=True), lzma.decompress)
    elif a[:4] == b'BMZ2':
        k, = struct.unpack_from('<I', a, 4); h = 8 + 12 * k; n = _swap(f, a[:h] + squash.tight(lzma.decompress(a[h:])), squash.unsquash)
    elif a[:4] == b'BMZ1':
        k, = struct.unpack_from('<I', a, 4); h = 8 + 12 * k; b = b'BMZ2' + a[4:h] + squash.tight(zlib.decompress(a[h:])); assert squash.unsquash(b) == squash.unsquash(a); f.write_bytes(b); n = len(a) - len(b)
    return n


def to_txo(setname):
    """pack a set's images for the graphics card: far less memory, and no unpacking at start-up. Directions (_nrm) fall apart into
    little squares in the common packing, so x and y get a packing of their own and z rides in the see-through channel of _orm"""
    from panda3d.core import Filename, StringStream, Texture
    from cozy import squash
    out = GAME / 'assets' / 'textures'; out.mkdir(parents=True, exist_ok=True)

    def pack(name, fmt, planes, mode):
        t = Texture(name); h, w = planes[0].shape; t.setup2dTexture(w, h, Texture.T_unsigned_byte, fmt)
        t.setRamImage(np.stack(planes, 2).tobytes()); t.setMinfilter(Texture.FT_linear_mipmap_linear); t.generateRamMipmapImages()
        if not t.compressRamImage(mode, Texture.QL_best):
            print('not packed', name)
        f = out / (name + '.txo.pz')
        if late(name):
            s = StringStream(); t.writeTxo(s, name); f.unlink(missing_ok=True); f.with_suffix('.xz').write_bytes(squash.tight(s.getData(), image=True))
        else:
            t.write(Filename.fromOsSpecific(str(f)))

    def planes(png):
        t = Texture('src'); t.read(Filename.fromOsSpecific(str(png))); n = t.getNumComponents()
        a = np.frombuffer(bytes(t.getRamImage()), np.uint8).reshape(t.getYSize(), t.getXSize(), n); return [a[:, :, k] for k in range(n)]      # blue, green, red, alpha
    def half(p, least=2048):
        """directions and shade ship at half the size of the colour: the eye reads detail from the colour, and they are two thirds of the download"""
        if p[0].shape[0] < least:
            return p
        return [((c[0::2, 0::2].astype(np.uint16) + c[1::2, 0::2] + c[0::2, 1::2] + c[1::2, 1::2] + 2) >> 2).astype(np.uint8) for c in p]
    tiny = setname.endswith('_far') and setname != 'town_kwall_far'          # houses seen from a street away: small pictures will do
    folder = ART / 'textures' / setname; nrm = folder / (setname + '_nrm.png')
    for png in sorted(folder.glob('*.png')):
        p = planes(png)
        if png == nrm:
            q = half([p[2], p[1]]); pack(png.stem, Texture.F_rg, q if setname in FINE else half(half(q, 1024), 512 if tiny else 4096), Texture.CM_rgtc)          # x first: that is how the card reads this packing
        elif png.stem == setname + '_orm' and nrm.exists():
            q = half(p[:3] + [planes(nrm)[0]]); pack(png.stem, Texture.F_rgba, half(half(q, 1024), 512 if tiny else 4096), Texture.CM_dxt5)          # shade changes slowly: a quarter will do
        elif len(p) == 4:
            pack(png.stem, Texture.F_rgba, p, Texture.CM_dxt5 if 'sheet' in png.stem or 'ground' in png.stem else Texture.CM_dxt1)
        else:
            pack(png.stem, Texture.F_rgb, half(p) if (setname in PLAIN or (setname.startswith('hall_') and setname not in SHARP)) and png.stem == setname + '_col' else p, Texture.CM_dxt1)


def blender(script, fast):
    t = time.time(); env = dict(os.environ, ART_FAST='1' if fast else '')
    r = subprocess.run([BLENDER, '-b', '--factory-startup', '--python-exit-code', '1', '-t', '6', '--python', str(script)], env=env, capture_output=True, text=True, errors='replace')
    print(f'{script.stem}: {"ok" if r.returncode == 0 else "FAILED"} in {time.time() - t:.0f} s', flush=True)
    (ART / '_out' / (script.stem + '.log')).write_text(r.stdout + r.stderr, encoding='utf8')
    if r.returncode:
        print((r.stdout + r.stderr)[-3000:])
    return r.returncode == 0


def alone():
    """only one build at a time: a second one would read images the first is still writing. Windows lets go when we end, however we end"""
    import msvcrt
    (ART / '_out').mkdir(exist_ok=True); f = open(ART / '_out' / 'build.lock', 'a+'); f.seek(0)
    try:
        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        sys.exit('another build_art is running: wait for it to end')
    return f


def finish(scripts, folders=(), images=True):
    """images and models of these scripts (None: of all) into the game folder"""
    from concurrent.futures import ProcessPoolExecutor
    sets, models = set(folders), []
    for f in sorted((ART / '_out').glob('*.npz')):
        z = np.load(f)
        if 'script' in z.files and (scripts is None or str(z['script']) in scripts):
            sets.add(str(z['set']))
            if (ART / 'textures' / str(z['set']) / f"{z['set']}_nrm.png").exists():         # a sheet of pictures alone needs no model
                models.append(f.stem)
    with ProcessPoolExecutor(6) as ex:
        list(ex.map(to_txo, sorted(sets) if images else ())); list(ex.map(to_bam, models))
    write_feet(); write_moves()
    print(f'{len(sets)} image sets and {len(models)} models packed')


def write_moves():
    """the movements of people and animals (art/lib/moves.py) as one image the graphics card reads, and where each of them starts in it"""
    import json
    from panda3d.core import Filename, Texture
    sys.path.insert(0, str(ART / 'lib')); import moves
    rows, index = moves.bake(); t = Texture('folk_moves'); t.setup2dTexture(rows.shape[1], rows.shape[0], Texture.T_float, Texture.F_rgba32); t.setRamImage(np.round(rows[:, :, [2, 1, 0, 3]] * 16384).astype('<f4').__truediv__(16384).astype('<f4').tobytes())
    t.setMinfilter(Texture.FT_nearest); t.setMagfilter(Texture.FT_nearest); t.write(Filename.fromOsSpecific(str(GAME / 'assets' / 'textures' / 'folk_moves.txo.pz')))
    info = {r: dict(frames=moves.N, clips=index[r], bones=[b[0] for b in bones], head=next(([i, *b[2]] for i, b in enumerate(bones) if b[0] == 'head'), None)) for r, (bones, _) in moves.RIGS.items()}
    (OUT / 'folk_moves.json').write_text(json.dumps(info, separators=(',', ':')), encoding='utf8')


def write_feet():
    """where the cabin's furniture touches the floor, worked out here once so that walking into the cabin does not wait for it"""
    import json
    sys.path.insert(0, str(OUT.parents[1])); os.chdir(OUT.parents[1])
    from cozy import home_art
    if all((OUT / (n + '.bmz')).exists() for n in home_art.STANDING):
        d = {n: [[round(float(v), 3) for v in (*lo, *hi)] for lo, hi in home_art.find_feet(n)] for n in home_art.STANDING}
        (OUT / 'feet.json').write_text(json.dumps(d, separators=(',', ':')), encoding='utf8')


def main():
    lock = alone(); names = [a for a in sys.argv[1:] if not a.startswith('--')]; force = '--force' in sys.argv; fast = '--fast' in sys.argv
    if '--squeeze' in sys.argv:
        return squeeze()
    if '--models' in sys.argv:
        return finish(names or None, images=False)
    if '--pack' in sys.argv:
        return finish(names or None, () if names else [d.name for d in (ART / 'textures').iterdir() if d.is_dir()])
    scripts = [s for s in sorted(ART.glob('*/*.py')) if s.parent.name not in ('lib', '_out') and (not names or s.stem in names)]
    lib = max(s.stat().st_mtime for s in (ART / 'lib').glob('*.py'))
    old = [s for s in scripts if force or names or not (OUT / (s.stem + '.bmz')).exists() or (OUT / (s.stem + '.bmz')).stat().st_mtime < max(lib, s.stat().st_mtime)]
    with ThreadPoolExecutor(3) as ex:
        good = list(ex.map(lambda s: blender(s, fast), old))
    finish([s.stem for s, ok in zip(old, good) if ok])
    print(f'{sum(good)} of {len(old)} built'); sys.exit(0 if all(good) else 1)


if __name__ == '__main__':
    main()
