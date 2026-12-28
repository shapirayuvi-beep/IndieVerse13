"""Packs the pictures of art/title/starkeeper.py (art/_out/title) for the title screen: py -3.13 tools/make_title_table.py [source folder]
Writes assets/title/table: room_l/room_r (the room in two halves, with a hole for the window), far/near (what is seen through it, cut from assets/title/shot),
arms, things, bits (sheets of cut-outs) and table.json (where everything goes, in dots of a 1920x1080 picture)."""
import json, os, sys
import numpy as np
from panda3d.core import Filename, PNMImage, Texture, loadPrcFileData
loadPrcFileData('', 'textures-power-2 none')
SRC = sys.argv[1] if len(sys.argv) > 1 else '../art/_out/title'; OUT = 'assets/title/table'; SHOT = 'assets/title/shot'
THINGS = ('ship', 'chart', 'gears', 'gramophone', 'book', 'lantern'); N, ARMS = 8, 12


def read(p, ch=4):
    t = Texture(); assert t.read(Filename.fromOsSpecific(p)), p
    a = np.frombuffer(t.getRamImageAs('BGRA'[:ch] if ch > 1 else 'R').getData(), np.uint8).reshape(t.getYSize(), t.getXSize(), ch); return a[::-1].astype(np.float32) / 255


def bleed(a):
    """carry the colours a little way out into the empty dots, so neither JPEG nor smaller sizes draw a dark line round a thing"""
    c, m = a[..., :3] * a[..., 3:], a[..., 3:].copy(); out = a[..., :3].copy(); have = a[..., 3:] > .5; out[~have[..., 0]] = 0; c = out.copy(); m = have.astype(np.float32)
    for _ in range(12):
        s, w = c.copy(), m.copy()
        for ax in (0, 1):
            for d in (-1, 1): s += np.roll(c, d, ax); w += np.roll(m, d, ax)
        new = np.where(m > 0, c, s / np.maximum(w, 1)); m = np.where(m > 0, 1.0, (w > 0).astype(np.float32)); c = new
    return np.where(m > 0, c, .08)


def save(a, name, q=88):
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[::-1]; one = a.ndim == 2; t = Texture(); t.setup2dTexture(a.shape[1], a.shape[0], Texture.T_unsigned_byte, Texture.F_luminance if one else Texture.F_rgb); t.setRamImage(np.ascontiguousarray(a).tobytes())
    loadPrcFileData('', f'jpeg-quality {q}'); p = f'{OUT}/{name}'; assert t.write(Filename.fromOsSpecific(p)); print(f'{name:14s}{a.shape[1]}x{a.shape[0]}  {os.path.getsize(p) // 1024} KB')


def pair(a, name, q=88): save(bleed(a), name + '.jpg', q); save(np.round(a[..., 3] * 31) / 31, name + '_a.png')


def small(a, w, h):
    """shrink by area"""
    def ax(a, n):
        m = a.shape[0]; c = np.concatenate([np.zeros((1,) + a.shape[1:], np.float32), np.cumsum(a, 0, dtype=np.float64).astype(np.float32)]); e = np.linspace(0, m, n + 1); i = np.minimum(e.astype(int), m - 1); f = (e - i)[:, None, None]; v = c[i] + (c[i + 1] - c[i]) * f; return (v[1:] - v[:-1]) / (m / n)
    return ax(ax(a, h).swapaxes(0, 1), w).swapaxes(0, 1)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); L = json.load(open(f'{SRC}/layout.json')); B = L['boxes']
    room = read(f'{SRC}/room.png'); half = room.shape[1] // 2; pair(room[:, :half], 'room_l', 86); pair(room[:, half:], 'room_r', 86); room = None
    w, h = B['arms0'][2:]; sh = np.zeros((h * 6, w * 2, 4), np.float32)
    for i in range(ARMS): sh[i // 2 * h:(i // 2 + 1) * h, i % 2 * w:(i % 2 + 1) * w] = read(f'{SRC}/arms{i}.png')
    pair(sh, 'arms', 70); s = B['ship0'][2]; sh = np.zeros((s * 7, s * 7, 4), np.float32)
    for k, nm in enumerate(THINGS):
        for f in range(N): i = k * N + f; sh[i // 7 * s:(i // 7 + 1) * s, i % 7 * s:(i % 7 + 1) * s] = read(f'{SRC}/{nm}{f}.png')
    sh[..., :3] **= .88; pair(sh, 'things', 82); sh = np.zeros((336, 640, 4), np.float32); at = dict(drawer=(0, 0), sun=(0, 108), sleeper=(140, 108))
    for nm, (x, y) in at.items(): a = read(f'{SRC}/{nm}.png'); sh[y:y + a.shape[0], x:x + a.shape[1]] = a
    pair(sh, 'bits', 90)
    far = read(f'{SHOT}/far.jpg', 3); near = np.concatenate([read(f'{SHOT}/near.jpg', 3), read(f'{SHOT}/near_a.png', 1)], 2)
    save(small(far[0:800, 1065:1920], 684, 640), 'far.jpg', 88); n = small(near[:, 530:1650], 672, 648); save(n[..., :3], 'near.jpg', 88); save(n[..., 3], 'near_a.png')          # its colours are whole everywhere: nothing to bleed
    L.update(bits={k: [*v, *B[k][2:]] for k, v in at.items()}, view=dict(far=[908, 6, 684, 640], near=[914, 6, 672, 648]), things=list(THINGS)); json.dump(L, open(f'{OUT}/table.json', 'w')); print('all', sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT)) // 1024, 'KB')
