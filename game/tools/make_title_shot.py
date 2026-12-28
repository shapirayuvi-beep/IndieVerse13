"""The picture behind the title, joined from pictures taken in the game itself (COZY_TITLEART in cozy/autotest.py):

    py -3.13 tools/make_title_shot.py <folder with 0_all, 0_sky, 0_black, 0_white .png> [assets/title/shot]
Writes far.jpg (space and the other worlds), near.jpg + near_a.png (the world we stand on and how much of each dot it covers)."""
import os, sys
import numpy as np
from panda3d.core import Filename, PNMImage, Texture, loadPrcFileData
loadPrcFileData('', 'jpeg-quality 91\ntextures-power-2 none')


def read(p):
    t = Texture(); assert t.read(Filename.fromOsSpecific(p)), p
    return np.frombuffer(t.getRamImageAs('BGR').getData(), np.uint8).reshape(t.getYSize(), t.getXSize(), 3).astype(np.float32) / 255


def write(a, p):
    a = (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8); t = Texture(); one = a.ndim == 2
    t.setup2dTexture(a.shape[1], a.shape[0], Texture.T_unsigned_byte, Texture.F_luminance if one else Texture.F_rgb); t.setRamImage(a.tobytes()); assert t.write(Filename.fromOsSpecific(p)); print(p, os.path.getsize(p) // 1024, 'KB')


src = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else 'assets/title/shot'; os.makedirs(out, exist_ok=True)
al, sky, b, w = (read(os.path.join(src, f'0_{k}.png')) for k in ('all', 'sky', 'black', 'white'))
gap = w - b; full = np.percentile(gap, 97, axis=(0, 1)); a = 1 - np.clip((gap / full).mean(axis=2), 0, 1); a = np.clip((a - 0.06) / 0.88, 0, 1)
H, W = a.shape
Y = 1 - np.arange(H)[:, None] / H; X = np.arange(W)[None, :] / W                    # rows run from the bottom up
a *= np.clip((Y - .30) / .04, 0, 1) * (1 - np.clip((X - .905) / .02, 0, 1) * np.clip((.655 - Y) / .01, 0, 1))                       # a starlight and stones of the belt belong to the far picture
near = al.copy(); far = sky
write(far, os.path.join(out, 'far.jpg')); write(near, os.path.join(out, 'near.jpg')); write(a, os.path.join(out, 'near_a.png'))
write(far * (1 - a[..., None]) + near * a[..., None], os.path.join(src, 'joined.png'))
