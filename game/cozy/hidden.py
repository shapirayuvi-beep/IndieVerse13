"""What the houses of a city hide is not drawn.

A city is a map of heights: from where you stand, each direction has a skyline made by the walls of the houses, and whatever lies behind it and lower is out of sight.
Hidden keeps that skyline and switches off the squares, houses and people behind it. It only ever errs on the side of drawing too much: houses count as a little
smaller than they are, roofs do not count at all, and everything else counts as a little larger."""
import math

import numpy as np
from panda3d.core import BitMask32, LODNode, Point3

STEP, RAYS, REACH = 1.5, 720, 420.0          # metres between two looks along a ray, directions, how far they go
SLICES = 6                                   # the skyline is taken in this many pictures
MARGIN = 0.9                                 # metres you may walk before the skyline is taken again; walls count as this much thinner, things as this much wider
EVERYONE = BitMask32.allOn() ^ BitMask32.bit(31)          # all cameras; the last bit belongs to hide() itself, so both can be used on one node
STILL = ('parts', 'moonlight', 'windows', 'bulbs', 'beams', 'halos', 'body', 'leaf', 'glow', 'dark', 'ladder', 'blocks', 'place-door', 'things', 'site', 'wires', 'poster', 'card', 'token', 'statue', 'hall', 'folk', 'sign', 'shade', 'lamp')

# in a grown city these small lights and shadows are not drawn from further away than this (metres; on the high settings half as far again)
FAR_OFF = dict(moonlight=100.0, beams=110.0, wires=90.0, bulbs=130.0, halos=130.0, shade=80.0, glow=170.0, windows=170.0, lamps=60.0)

_rays = None


def skyline(heights, x0, y0, eye, out=None, first=0, last=RAYS):
    """heights: metres of solid wall on a grid of STEP; returns for every direction and distance the steepest slope met before it.
    out, first, last: fill only these directions of out, so the work can be spread over a few pictures"""
    global _rays
    if _rays is None:                         # the same for every place, and most of the work: once is enough
        d = (np.arange(int(REACH / STEP)) + 0.5) * STEP; a = np.arange(RAYS) / RAYS * math.tau
        _rays = (np.outer(np.cos(a), d) / STEP + 4096.0).astype(np.float32), (np.outer(np.sin(a), d) / STEP + 4096.0).astype(np.float32), (1.0 / (d + STEP)).astype(np.float32)
    X, Y, part = _rays[0][first:last], _rays[1][first:last], _rays[2]; nx, ny = heights.shape
    i = (X + np.float32((eye[0] - x0) / STEP)).astype(np.int32); i -= 4096; j = (Y + np.float32((eye[1] - y0) / STEP)).astype(np.int32); j -= 4096          # 4096: cutting off is rounding down only above zero
    ok = (i.view(np.uint32) < nx) & (j.view(np.uint32) < ny); i *= ny; i += j; i[~ok] = 0; up = heights.ravel().take(i); up -= np.float32(eye[2]); up[~ok] = -9.0
    out = np.empty((RAYS * 3, up.shape[1]), np.float32) if out is None else out; s = out[first:last]; np.multiply(up, part, out=s); s[up <= 0.0] = -1.0; s[:, 0] = -1.0; np.maximum.accumulate(s, 1, out=s); out[RAYS + first:RAYS + last] = s; out[2 * RAYS + first:2 * RAYS + last] = s
    return out                                # three turns, so a range of directions never wraps


def seen(line, eye, boxes):
    """boxes: x0, y0, x1, y1, top for each thing; True where any part of it may stand out over the skyline"""
    b = np.asarray(boxes, float); dx = np.maximum(np.maximum(b[:, 0] - eye[0], eye[0] - b[:, 2]), 0); dy = np.maximum(np.maximum(b[:, 1] - eye[1], eye[1] - b[:, 3]), 0); near = np.hypot(dx, dy); out = np.ones(len(b), bool)
    mid = np.arctan2((b[:, 1] + b[:, 3]) / 2 - eye[1], (b[:, 0] + b[:, 2]) / 2 - eye[0]); w = np.zeros(len(b))
    for px, py in ((0, 1), (0, 3), (2, 1), (2, 3)):
        q = np.arctan2(b[:, py] - eye[1], b[:, px] - eye[0]) - mid; w = np.maximum(w, np.abs((q + math.pi) % math.tau - math.pi))
    k = RAYS / math.tau; lo = np.floor((mid - w) * k).astype(int) - 1 + RAYS; hi = np.ceil((mid + w) * k).astype(int) + 2 + RAYS; col = np.minimum((near / STEP).astype(int) - 1, line.shape[1] - 1)
    slope = np.where(b[:, 4] > eye[2], (b[:, 4] - eye[2]) / np.maximum(near, 0.1), 0.0)
    far = np.nonzero(near > 4.0)[0]
    if len(far):                              # the lowest point of the skyline in the range of each, all ranges in one go
        n = hi[far] - lo[far]; at = np.concatenate([[0], np.cumsum(n)[:-1]]); row = np.arange(n.sum()) - np.repeat(at - lo[far], n)
        out[far] = np.minimum.reduceat(line[row, np.repeat(col[far], n)], at) < slope[far]
    return out


class Hidden:
    """the skyline of one city, and what it switches off"""
    def __init__(self, city):
        self.c = city; x0, y0, x1, y1 = city.full if getattr(city, 'full', None) else (-city.W / 2, city.y0, city.W / 2, city.y0 + city.D); self.x0, self.y0 = x0 - 6, y0 - 6
        nx, ny = int((x1 - x0 + 12) / STEP) + 1, int((y1 - y0 + 12) / STEP) + 1; X, Y = np.meshgrid(self.x0 + (np.arange(nx) + 0.5) * STEP, self.y0 + (np.arange(ny) + 0.5) * STEP, indexing='ij'); self.H = H = np.full((nx, ny), -50.0, np.float32)
        for h in city.notes.houses:
            a = math.radians(h['face']); u = (X - h['x']) * math.cos(a) + (Y - h['y']) * math.sin(a); v = -(X - h['x']) * math.sin(a) + (Y - h['y']) * math.cos(a); m = MARGIN + 0.2
            q = (np.abs(u) < h['w'] / 2 - m) & (np.abs(v) < h['d'] / 2 - m); H[q] = np.maximum(H[q], h.get('z', 0.0) + h['h'] - 0.5)
        self.parts, self.boxes, self.on = [], [], None; self.far = [] if getattr(city, 'big', None) is not None else None; self.k = 1.0 if city.g.save.get('quality') == 'low' else 1.5; self.at = self.line = self.todo = self.spare = None; self.movers = {}; self.off = 0; self.gone = set()          # gone: who of those that move about is out of sight now
        for n in city.node.getChildren():
            if n.getName().split('-')[0].rstrip('0123456789') in STILL or n.getName() == 'city-shade':
                self._take(n)
        if getattr(city, 'night', None) is not None:
            for n in city.night.stand.getChildren():                # the plain town that the wet stones mirror
                self._take(n)
        self.far = np.array(self.far) if self.far else None
        self.boxes = np.array(self.boxes) if self.boxes else np.zeros((0, 5))

    def _take(self, n):
        name = n.getName(); box = n.getPythonTag('box') if n.hasPythonTag('box') else None
        if box is None:
            b = n.getTightBounds(n.getTop()) if n.getTop() != self.c.node.getTop() else n.getTightBounds(self.c.node)
            if b is None or not b:
                return                                    # still empty and nobody said how big it will be: always drawn
            box = (b[0].x, b[0].y, b[1].x, b[1].y, b[1].z)
        if name in ('things', 'site', 'fine', 'parts'):
            [self._take(q) for q in n.getChildren()]; return
        kind = name.split('-')[-1] if name == 'city-shade' else name; far = FAR_OFF.get(kind, 1e9) if self.far is not None and box[4] < 40.0 else 1e9          # what stands higher is the glow of the sky
        if name != 'super' and max(box[2] - box[0], box[3] - box[1]) > 150:
            return
        self.parts.append(n); m = MARGIN; self.far.append(far * self.k) if self.far is not None else None; self.boxes.append((box[0] - m, box[1] - m, box[2] + m, box[3] + m, box[4] + 0.3))
        if name == 'super':
            [self._take(q) for q in n.find('near').getChildren()]
        if name == 'place-door' and self.far is not None and not (q := n.find('lamps')).isEmpty():
            self._take(q)
        if name in ('blocks', 'lines'):
            fine = n.find('fine')                             # not every city has a finer step under it
            [self._take(q) for q in (fine.getChildren() if not fine.isEmpty() else ())]

    def sees(self, x, y, top, r=1.6):
        """is anything of a person or a cart at x, y in sight?"""
        return self.line is None or bool(seen(self.line, self.eye, [(x - r, y - r, x + r, y + r, top)])[0])

    def follow(self, node, top=2.4, r=1.6):
        """a node that moves about by itself: it is looked at again and again"""
        self.movers[node] = (top, r)

    def update(self, eye, clock=0):
        """eye in the city's own coordinates; does its work only when you have moved a step, people are looked at in turns"""
        far = 99.0 if self.at is None else abs(eye[0] - self.at[0]) + abs(eye[1] - self.at[1]) + abs(eye[2] - self.at[2]) * 2
        if far > 3.0:                                         # a jump: all at once
            self.todo = None; self.at = tuple(eye); self.next = (eye[0], eye[1], eye[2] + 0.35); self.fresh = skyline(self.H, self.x0, self.y0, self.next); done = True
        else:                                                 # on foot: a sixth of the round in each picture, so that no picture has to wait for it
            if self.todo is None and far > 0.3:
                self.at = tuple(eye); self.next = (eye[0], eye[1], eye[2] + 0.35); self.todo = 0; self.fresh = np.empty_like(self.line) if self.spare is None else self.spare
            done = False
            if self.todo is not None:
                k = RAYS // SLICES; skyline(self.H, self.x0, self.y0, self.next, self.fresh, self.todo * k, self.todo * k + k); self.todo += 1; done = self.todo == SLICES
        if done:
            self.todo = None; self.spare, self.line, self.eye = self.line, self.fresh, self.next
            if len(self.boxes):
                on = seen(self.line, self.eye, self.boxes)
                if self.far is not None:
                    b, e = self.boxes, self.eye; on &= np.hypot(np.maximum(np.maximum(b[:, 0] - e[0], e[0] - b[:, 2]), 0), np.maximum(np.maximum(b[:, 1] - e[1], e[1] - b[:, 3]), 0)) < self.far
                for i in np.nonzero(on != self.on)[0] if self.on is not None else range(len(on)):
                    self._show(self.parts[i], on[i])
                self.on = on; self.off = int((~on).sum())
        self.turn = getattr(self, 'turn', 0) + 1
        if self.turn % 12 == 1 and self.movers and self.line is not None:
            ns = [n for n in self.movers if not n.isEmpty()]; P = [(n.getPos(self.c.node), self.movers[n]) for n in ns]
            if ns:
                for n, s in zip(ns, seen(self.line, self.eye, [(p.x - r, p.y - r, p.x + r, p.y + r, p.z + t) for p, (t, r) in P])):
                    self._show(n, s); self.gone.discard(n) if s else self.gone.add(n)

    @staticmethod
    def _show(n, on):
        if not n.isEmpty():
            n.show(EVERYONE) if on else n.hide(EVERYONE)

    def all(self):
        """draw everything again"""
        [self._show(n, True) for n in (*self.parts, *self.movers)]; self.gone.clear(); self.at = self.on = self.line = self.todo = self.spare = None
