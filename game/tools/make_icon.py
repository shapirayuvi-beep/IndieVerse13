"""The program's icon, from the title's own picture of the acorn ship (art/title/starkeeper.py):  py -3.13 tools/make_icon.py
Writes tools/icon/icon_<size>.png; setup.py puts them into the exe."""
from pathlib import Path
from panda3d.core import Filename, PNMImage

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT.parent / 'art/_out/title/ship4.png', ROOT / 'tools/icon'

src = PNMImage()
if not src.read(Filename.fromOsSpecific(str(SRC))):
    raise SystemExit(f'no picture {SRC}')
w, h = src.getXSize(), src.getYSize()
solid = [(x, y) for y in range(h) for x in range(w) if src.getAlpha(x, y) > 0.1]
x0, x1 = min(p[0] for p in solid), max(p[0] for p in solid) + 1
y0, y1 = min(p[1] for p in solid), max(p[1] for p in solid) + 1
side = int(max(x1 - x0, y1 - y0) * 1.08)
big = PNMImage(side, side, 4); big.fill(0.05, 0.03, 0.02); big.alphaFill(0)
big.copySubImage(src, (side - (x1 - x0)) // 2, (side - (y1 - y0)) // 2, x0, y0, x1 - x0, y1 - y0)
OUT.mkdir(exist_ok=True)
for n in (256, 128, 48, 32, 16):
    im = PNMImage(n, n, 4); im.quickFilterFrom(big) if n < side else im.gaussianFilterFrom(0.7, big)
    im.write(Filename.fromOsSpecific(str(OUT / f'icon_{n}.png')))
print('icons', OUT, 'from', side, 'px')
