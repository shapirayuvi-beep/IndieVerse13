"""Dev-time tool: draws the sample game covers into assets/covers/ (needs Pillow).
Run: python tools/make_covers.py"""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from cozy.data import GAMES  # noqa: E402

PAL = {
    'pvp': ['#2a0b18', '#c8323c', '#f08a4b', '#ffe0b0'], 'horror': ['#050a08', '#2b4a3a', '#c8f0a0', '#efe7c8'],
    'open': ['#2a4a8a', '#ec92c4', '#ffd36b', '#4f8a3c'], 'cozy': ['#3a1f1a', '#d08a3a', '#ffe08a', '#fff4dc'],
    'puzzle': ['#071d26', '#3fb7b0', '#f5e6a3', '#ffffff'], 'platformer': ['#0d1640', '#5b8def', '#ffd36b', '#ec92c4'],
}
FONT = os.path.join(ROOT, 'assets', 'fonts', 'Comfortaa-Bold.ttf')


def hexrgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def cover(g):
    gid, title, studio, genre = g[0], g[1], g[2], g[3]
    W, H = 384, 512
    r = random.Random(gid)
    p = [hexrgb(x) for x in PAL[genre]]
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(p[0], p[1], (y / H) ** 1.3))
    # soft glow
    glow = Image.new('RGB', (W, H), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    cx, cy = r.randint(90, 290), r.randint(110, 230)
    for k in range(40, 0, -1):
        gd.ellipse([cx - k * 5, cy - k * 5, cx + k * 5, cy + k * 5], fill=lerp((0, 0, 0), p[2], (1 - k / 40) ** 2 * 0.7))
    im = Image.blend(im, Image.eval(glow, lambda v: v), 0.0)
    im = Image.composite(im, im, Image.new('L', (W, H), 255))
    im.paste(Image.blend(im, glow, 0.45), (0, 0))
    d = ImageDraw.Draw(im)
    # stars
    for _ in range(60):
        x, y = r.randint(0, W), r.randint(0, int(H * 0.6)); s = r.choice([1, 1, 2])
        d.ellipse([x, y, x + s, y + s], fill=p[3])
    # landscape layers
    for layer in range(3):
        base = H * (0.55 + layer * 0.1)
        col = lerp(p[0], p[1], 0.6 - layer * 0.25)
        pts = [(0, H)]
        for x in range(0, W + 32, 32):
            pts.append((x, base + math.sin(x * 0.02 + layer * 2 + r.random()) * 18 - r.random() * 20))
        pts.append((W, H))
        d.polygon(pts, fill=col)
    # motif: a big simple shape per genre
    mx, my = W // 2, int(H * 0.38)
    if genre == 'pvp':
        for s in (-1, 1):
            d.line([(mx - 90 * s, my + 90), (mx + 90 * s, my - 90)], fill=p[3], width=10)
            d.line([(mx - 50 * s - 20, my + 40), (mx - 50 * s + 20, my + 60)], fill=p[2], width=10)
    elif genre == 'horror':
        d.ellipse([mx + 30, my - 110, mx + 110, my - 30], fill=p[3])
        for i in range(6):
            x = 30 + i * 60 + r.randint(-10, 10)
            d.polygon([(x, H * 0.72), (x + 22, H * 0.42 + r.randint(0, 40)), (x + 44, H * 0.72)], fill=(10, 18, 14))
        d.rectangle([mx - 14, my + 10, mx + 14, my + 50], fill=p[2])
    elif genre == 'open':
        d.ellipse([mx - 60, my - 60, mx + 60, my + 60], fill=p[2])
        for k in range(8):
            a = k / 8 * math.tau
            d.ellipse([mx + math.cos(a) * 95 - 18, my + math.sin(a) * 95 - 18, mx + math.cos(a) * 95 + 18, my + math.sin(a) * 95 + 18], fill=p[1])
    elif genre == 'cozy':
        d.rectangle([mx - 70, my - 10, mx + 70, my + 90], fill=p[1]); d.polygon([(mx - 90, my), (mx, my - 80), (mx + 90, my)], fill=(120, 60, 40))
        d.rectangle([mx - 50, my + 20, mx - 15, my + 50], fill=p[2]); d.rectangle([mx + 10, my + 40, mx + 40, my + 90], fill=(60, 30, 20))
    elif genre == 'puzzle':
        for i, (dx, dy) in enumerate([(-60, 20), (0, 20), (-30, -40), (60, 20)]):
            d.rectangle([mx + dx - 28, my + dy - 28, mx + dx + 28, my + dy + 28], fill=p[i % 2 + 1], outline=p[3], width=3)
    else:
        for i in range(4):
            x, y = 40 + i * 80, my + 60 - i * 40
            d.rounded_rectangle([x, y, x + 70, y + 16], 6, fill=p[2])
        d.ellipse([mx + 50, my - 110, mx + 110, my - 50], fill=p[3])
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    d = ImageDraw.Draw(im)
    # title plate
    d.rectangle([0, H - 140, W, H], fill=(14, 8, 24))
    f = ImageFont.truetype(FONT, 38); words = title.split(); lines, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) > W - 40 and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur)
    if len(lines) > 2:
        f = ImageFont.truetype(FONT, 30)
    y = H - 122 if len(lines) > 1 else H - 104
    for ln in lines[:2]:
        d.text((W / 2, y), ln, font=f, fill=(246, 241, 230), anchor='mt'); y += 44
    d.text((W / 2, H - 26), studio, font=ImageFont.truetype(FONT, 18), fill=p[2], anchor='ms')
    d.rectangle([4, 4, W - 5, H - 5], outline=(246, 241, 230), width=3)
    im.save(os.path.join(ROOT, 'assets', 'covers', gid + '.png'), optimize=True)


if __name__ == '__main__':
    for g in GAMES:
        cover(g)
    print('covers:', len(GAMES))
