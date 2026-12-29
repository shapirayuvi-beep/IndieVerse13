"""The layers of the welcome films, smaller: the picture of each one as a JPEG and its outline as a grey PNG beside it (intro.py puts them together again).
Run it after make_film_art.py: py -3.13 tools/pack_films.py. It prints how far the packed pictures are from the painted ones, weighted by what can be seen."""
import json
import pathlib

import numpy as np
from panda3d.core import Filename, PNMFileTypeRegistry, PNMImage, loadPrcFileData

loadPrcFileData('', 'jpeg-quality 93\ntextures-power-2 none')          # none: a texture read here must keep its own size
ROOT = pathlib.Path(__file__).resolve().parent.parent / 'assets' / 'films'


def read(f):
    from panda3d.core import Texture
    t = Texture(); t.read(Filename.fromOsSpecific(str(f))); a = np.frombuffer(bytes(t.getRamImageAs('RGBA')), np.uint8).reshape(t.getYSize(), t.getXSize(), 4); return a[::-1]


def size_of(f):
    from panda3d.core import PNMImageHeader
    h = PNMImageHeader(); h.readHeader(Filename.fromOsSpecific(str(f))); return h.getYSize(), h.getXSize()


def write(f, a):
    from panda3d.core import Texture
    h, w = a.shape[:2]; grey = a.ndim == 2; t = Texture(); t.setup2dTexture(w, h, Texture.T_unsigned_byte, Texture.F_luminance if grey else Texture.F_rgb); t.setRamImage((a if grey else a[:, :, ::-1])[::-1].tobytes()); im = PNMImage(); t.store(im); im.write(Filename.fromOsSpecific(str(f)))


def bleed(rgb, seen, n=12):
    """carry the colours a little beyond the outline, so that no dark rim comes in"""
    c = rgb.astype(np.float32) * seen[..., None]; w = seen.astype(np.float32)
    for _ in range(n):
        s, k = np.zeros_like(c), np.zeros_like(w)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            s += np.roll(c, (dy, dx), (0, 1)); k += np.roll(w, (dy, dx), (0, 1))
        new = (w == 0) & (k > 0); c[new] = s[new] / k[new][:, None]; w[new] = 1
    rest = w == 0; c[rest] = c[~rest].mean(0) if (~rest).any() else 0; return np.clip(c + 0.5, 0, 255).astype(np.uint8)


if __name__ == '__main__':
    was = now = 0; worst = 0.0
    for j in sorted(ROOT.glob('*/layers.json')):
        meta = json.loads(j.read_text(encoding='utf-8'))
        for name, m in meta.items():
            if not str(m.get('file', '')).endswith('.png') or 'alpha' in m:
                continue
            f = j.parent / m['file']; a = read(f); jp, al = f.with_suffix('.jpg'), f.with_name(f.stem + '_a.png'); write(jp, bleed(a[:, :, :3], a[:, :, 3] > 0)); write(al, a[:, :, 3]); b = read(jp)[:, :, :3].astype(float); al2 = read(al)[:, :, 0]
            assert a.shape[:2] == (size_of(f)) and (al2 == a[:, :, 3]).all(), f; d = (np.abs(b - a[:, :, :3]).mean(2) * a[:, :, 3] / 255).sum() / max(1, (a[:, :, 3] / 255).sum()); worst = max(worst, d); old, new = f.stat().st_size, jp.stat().st_size + al.stat().st_size
            if new < old * 0.85:
                was += old; now += new; m['file'], m['alpha'] = jp.name, al.name; f.unlink()
            else:
                jp.unlink(); al.unlink()
        j.write_text(json.dumps(meta), encoding='utf-8')
    print(f'{was} bytes became {now}; the largest mean difference of a layer: {worst:.2f} of 255')
